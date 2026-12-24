#!/usr/bin/env bash
set -euo pipefail

python="$("$(dirname "$0")/hook-python.sh" --resolve)" || exit 2
input="$(cat)"
command="$(printf '%s' "$input" | jq -r '.tool_input.command // .tool_input.cmd // ""')"

block() {
  printf 'BLOCKED: %s\nCommand: %s\n' "$1" "$command" >&2
  exit 2
}

[[ -z $command ]] && exit 0
"$python" -I "$(dirname "$0")/docket-owner.py" <<<"$input" 2>/dev/null || {
  status=$?
  if [[ $status == 4 ]]; then
    block "Approvals come only from the owner selecting Approve on docket's Pull requests screen. Do not ask for approval."
  fi
  if [[ $status == 5 ]]; then
    block 'Check docket guard paths --json and run task docket:install if outdated.'
  fi
  if [[ $status == 6 ]]; then
    block 'git did not answer within 2 seconds, so the guard could not tell whether this command writes a docket record. Try again once git responds.'
  fi
  if [[ $status == 3 ]]; then
    block 'The guard could not tell where this script writes. Write the file with the file tool or split the command so the destination is a literal path.'
  fi
  block 'Owner action or unclear target: ask the owner through a docket question.'
}

# Agents may push a named feature branch to the same name: `git push [-u] <remote> <branch>:<branch>`.
# The destination must be spelled out: with push.default=tracking/upstream, `git push origin <branch>`
# goes to the branch's upstream, which can be main. Everything else is blocked: main/master, HEAD, a bare
# push, force, delete, --all, --mirror, --tags, a '+' refspec, or a destination that differs from the source.
check_push_fallback() {
  if grep -Eq '(^|[;&|[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+push([[:space:]]|$)' <<<"$command"; then
    while IFS= read -r push; do
      if [[ ! $push =~ push([[:space:]]+(-u|--set-upstream))?[[:space:]]+[A-Za-z0-9._-]+[[:space:]]+([A-Za-z0-9._/-]+):([A-Za-z0-9._/-]+)[[:space:]]*$ ]]; then
        block "agents may only push a named feature branch with its destination spelled out: git push [-u] <remote> <branch>:<branch>."
      fi
      [[ ${BASH_REMATCH[3]} == "${BASH_REMATCH[4]}" ]] || block "push source and destination must be the same branch name."
      case "${BASH_REMATCH[4]}" in
        main | master | HEAD | */main | */master) block "main and master are protected; push a feature branch and open a pull request." ;;
      esac
    done < <(grep -oE 'git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+push[^;&|]*' <<<"$command")
    # In a repo that uses docket, the branch name carries its ticket id (question docket-q-e08a7bc3400bafb7).
    if ! reason="$("$python" -I "$(dirname "$0")/branch-ticket.py" <<<"$input" 2>&1)"; then
      block "${reason:-could not check the branch name for a ticket id.}"
    fi
  fi
}
# Root AGENTS.md says rm is aliased to trash in the human shell. In agent shells, block bare rm so deletes
# are explicit and reviewable. The system rm's full path remains possible when the user really asked for removal.
# Parse from the hook directory so mise/asdf finds the pinned shfmt even outside this repo.
# Bash 3.2 misparses backticks in a here-document nested inside $(...).
check_shell_command() {
  "$python" -I - "$0" 3<<<"$input" 2>&1 <<'PY'
from functools import cache
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

hook_dir = Path(sys.argv[1]).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(hook_dir))
# One limit for every parse in this run. docket-owner.py's worst passing case (4 s docket query,
# 3 s parser) plus this and start-up stays well inside the 15-second hook budget.
PARSER_LIMIT = 3
parser_timeout = (f'the shell parser (shfmt) did not answer within {PARSER_LIMIT} seconds; '
                  'the removal check refuses what it cannot parse.')
# macOS has only /bin/rm.
system_rm = '/usr/bin/rm' if os.path.exists('/usr/bin/rm') else '/bin/rm'
bare = f'bare rm is blocked; use {system_rm} only for explicit, intentional throwaway deletes.'
plugin_refusal = 'leave Claude plugin installs to the owner, with no sessions open'
pattern_kill = ('pkill -f, pkill --full and killall match processes by name or command line; '
                'stop a process by its recorded PID with kill <pid>.')

step_refusal = 'Use one short tracked command on that machine, or ticket it first.'
push_form_refusal = (
    'agents may only push a named feature branch with its destination spelled out: '
    'git push [-u] <remote> <branch>:<branch>.'
)
push_same_refusal = 'push source and destination must be the same branch name.'
push_main_refusal = 'main and master are protected; push a feature branch and open a pull request.'
push_remote_re = re.compile(r'^[A-Za-z0-9._-]+$')
push_branch_re = re.compile(r'^[A-Za-z0-9._/-]+$')
protected_branches = {'main', 'master', 'HEAD'}
git_restore_refusal = 'broad git checkout/restore can discard local changes.'
destructive_git_refusals = {
    'reset': 'git reset --hard destroys worktree state.',
    'clean': 'git clean with force can delete untracked work.',
    'branch': 'git branch -D force-deletes branches.',
    'checkout': git_restore_refusal,
    'restore': git_restore_refusal,
}
destructive_git_pattern = re.compile(r'\b(?:reset|clean|branch|checkout|restore)\b')
opaque_shell_word = '\x01'


def git_subcommand(args):
    words = list(args)
    while words and words[0].startswith('-'):
        flag = words.pop(0)
        if flag == '--':
            break
        if flag in ('-C', '-c', '--git-dir', '--work-tree', '--namespace', '--config-env'):
            if words:
                words.pop(0)
    return words


def check_push(rest):
    words = git_subcommand(rest)
    if not words:
        return False
    if '\0' in words[0]:
        sys.exit(push_form_refusal)
    if words[0] != 'push':
        return False
    args = words[1:]
    if args and args[0] in ('-u', '--set-upstream'):
        args = args[1:]
    if len(args) != 2:
        sys.exit(push_form_refusal)
    remote, refspec = args
    if '\0' in remote or '\0' in refspec:
        sys.exit(push_form_refusal)
    if not push_remote_re.fullmatch(remote) or refspec.count(':') != 1:
        sys.exit(push_form_refusal)
    src, dst = refspec.split(':', 1)
    if not (push_branch_re.fullmatch(src) and push_branch_re.fullmatch(dst)):
        sys.exit(push_form_refusal)
    if src != dst:
        sys.exit(push_same_refusal)
    if dst in protected_branches or dst.endswith(('/main', '/master')):
        sys.exit(push_main_refusal)
    return True


def check_destructive_git(name, rest):
    computed_name = '\0' in name
    if not computed_name and os.path.basename(name) != 'git':
        return
    words = git_subcommand(rest)
    if not words:
        return
    subcommand, *args = words
    if '\0' in subcommand and not computed_name:
        sys.exit('could not resolve the Git subcommand for destructive checks.')
    refusal = destructive_git_refusals.get(subcommand)
    if not refusal:
        return
    first = args[0] if args else ''
    relevant_args = args if subcommand == 'clean' else args[:1]
    if computed_name or any('\0' in arg for arg in relevant_args):
        sys.exit(refusal)
    if subcommand == 'reset' and first == '--hard':
        sys.exit(refusal)
    if subcommand == 'clean' and any(re.search(r'-[A-Za-z0-9]*f', arg) for arg in args):
        sys.exit(refusal)
    if subcommand == 'branch' and first == '-D':
        sys.exit(refusal)
    if subcommand in ('checkout', 'restore') and (
            first.startswith(('.', ':/', '--source=')) or first == '--source'):
        sys.exit(refusal)


def check_destructive_git_fallback(command):
    prefix = r'(^|[;&|[:space:]])git[[:space:]]+'
    rules = (
        ('reset', r'reset[[:space:]]+--hard([[:space:]]|$)'),
        ('clean', r'clean[[:space:]]+.*-[[:alnum:]]*f'),
        ('branch', r'branch[[:space:]]+-D([[:space:]]|$)'),
        ('restore', r'(checkout|restore)[[:space:]]+(\.|:/|--source[=[:space:]])'),
    )
    for subcommand, pattern in rules:
        result = subprocess.run(['grep', '-Eq', prefix + pattern], input=command, text=True)
        if result.returncode == 0:
            sys.exit(destructive_git_refusals[subcommand])



upstream_question_refusal = ('Solve it in docket or the skills, or record the gap on the ticket; '
                             'do not ask the owner to request it upstream.')

issue_kind = r'(?:issues?|(?:feature\s+)?requests?|bug\s+reports?)'
herdr = r'herdr\b(?!-)'
new_feature = r'(?:an?\s+)?(?:new\s+)?(?:feature|option)s?\b'
herdr_upstream = re.compile(
    r'\b(?:open(?:ing)?|fil(?:e|ing)|submit(?:ting)?|post(?:ing)?|rais(?:e|ing))\s+'
    r'(?:(?:an?|the|new|upstream|github)\s+){0,3}'
    rf'(?:{issue_kind}\s+(?:upstream\s+)?(?:on|in|with|to)\s+(?:the\s+)?{herdr}'
    rf"|{herdr}(?:['’]s)?\s+(?:upstream\s+)?{issue_kind}\b)"
    rf'|\brequest(?:ing)?\s+{new_feature}\s+(?:from|on|with)\s+{herdr}'
    rf'|\bask(?:ing)?\s+{herdr}\s+for\s+{new_feature}',
    re.IGNORECASE,
)


def herdr_upstream_question(program, args):
    if program not in ('docket', 'docket-cli'):
        return False
    words = iter(args)
    for verb in ('question', 'new'):
        if next((arg for arg in words if arg != '--json'), None) != verb:
            return False

    matches = False
    for arg in words:
        if arg == '--':
            break
        if arg in ('-h', '--help'):
            return False
        if not arg.startswith('--') or arg == '--json':
            continue
        flag, equals, value = arg.partition('=')
        if not equals:
            value = next(words, '')
        if flag in ('--title', '--ask') and herdr_upstream.search(value):
            matches = True
    return matches


def unsafe_step(program, args):
    if re.fullmatch(r'python[\d.]*', program):
        while args and args[0].startswith('-'):
            option = args[0]
            if option.startswith(('-c', '-m')) or option == '-':
                return False
            args = args[2:] if option in ('-W', '-X', '--check-hash-based-pycs') else args[1:]
            if option == '--':
                break
        if not args:
            return False
        program, args = os.path.basename(args[0]), args[1:]
        if program != 'ask.py':
            return False
    if program in ('docket', 'docket-cli'):
        args = [a for a in args if a != '--json']
        if args[:2] != ['step', 'create']:
            return False
        args = args[2:]
    elif program == 'ask.py' and args[:1] == ['step']:
        args = args[2:]  # step TICKET
    else:
        return False

    machine = False
    bad_run = False
    words = iter(args)
    for arg in words:
        if arg == '--':
            break
        if not arg.startswith('--') or arg in ('--help', '--json'):
            continue
        # Consume notes and other option values even when they look like flags.
        # The machine can follow the last action.
        flag, equals, value = arg.partition('=')
        if not equals:
            value = next(words, '\0')
        if flag == '--machine':
            if '\0' in value:
                return True
            machine = True
        elif flag == '--run' and (len(value) > 60 or any(op in value for op in ('\0', '&&', '|', ';'))):
            bad_run = True
    return machine and bad_run


# Global options from claude --help. A value can itself be named 'plugin'.
claude_values = {
    '--add-dir', '--agent', '--agents', '--allowedTools', '--allowed-tools', '--append-system-prompt',
    '--autocompact', '--betas', '--debug-file', '--disallowedTools', '--disallowed-tools', '--effort',
    '--environment', '--fallback-model', '--file', '--input-format', '--json-schema', '--max-budget-usd',
    '--mcp-config', '--model', '-n', '--name', '--output-format', '--permission-mode', '--permission-prompts',
    '--plugin-dir', '--plugin-url', '--remote-control-session-name-prefix', '--session-id', '--setting-sources',
    '--settings', '--system-prompt', '--system-prompt-snapshot', '--tools',
}
claude_optional = {'--cloud', '-d', '--debug', '--from-pr', '--prompt-suggestions', '--remote-control',
                   '-r', '--resume', '--teleport', '-w', '--worktree'}


def check_plugins(args, raw):
    help_flags = {'-h', '--help'}
    help_requested = False
    i = 0
    while i < len(args) and args[i].startswith('-'):
        option = args[i]
        i += 1
        if option == '--':
            break
        if option in help_flags:
            help_requested = True
        if option in claude_values or (option in claude_optional and i < len(args)
                and not args[i].startswith('-') and args[i] not in ('plugin', 'plugins')):
            i += 1
    if i >= len(args) or args[i] not in ('plugin', 'plugins'):
        return raw
    i += 1
    actions = {'install', 'i', 'enable', 'disable', 'update', 'uninstall', 'remove',
               'init', 'new', 'prune', 'autoremove'}
    if args[i:i + 1] == ['marketplace']:
        i += 1
        actions = {'add', 'remove', 'rm', 'update'}
        if args[i:i + 2] == ['help', 'rm']:
            return raw[:i + 2] + raw[i + 3:]
    if i < len(args) and args[i] in actions:
        for option in args[i + 1:]:
            if option == '--':
                break
            if option in help_flags:
                help_requested = True
        if not help_requested:
            sys.exit(plugin_refusal)
        # Exempt only the marketplace alias, not other bare rm arguments.
        if args[i] == 'rm':
            return raw[:i + 1] + raw[i + 2:]
    return raw


def word(parts, quoted=False, *, strict=False):
    # Keep expansions opaque. The AST walk visits executable substitutions separately.
    result = ''
    for part in parts:
        kind = part['Type']
        if strict and part.get('Dollar') and (kind == 'DblQuoted' or '\\' in part.get('Value', '')):
            # Locale translation or ANSI-C escapes can change the measured value.
            result += '\0'
        elif kind == 'Lit':
            value = part['Value']
            if strict and not quoted:
                # shfmt leaves tilde, glob and brace expansions in literal nodes.
                value = re.sub(r'\\.|^[~]|[*?]|\[.+?\]|\{[^{}]*(?:,|\.\.)[^{}]*\}',
                               lambda m: m[0] if m[0].startswith('\\') else '\0', value)
            escapes = r'\\([$`"\\])' if quoted else r'\\(.)'
            result += re.sub(escapes, r'\1', value)
        elif kind == 'SglQuoted':
            result += part.get('Value', '')
        elif kind == 'DblQuoted':
            result += word(part.get('Parts', []), True, strict=strict)
        else:
            result += '\0'
    return result


# These programs take a command after options. Consume option values only for
# the program that defines them (e.g. -n takes a value in xargs but not sudo).
option_values = {
    'xargs': {'-n', '-I', '-L', '-P', '-s', '-a', '-d', '-E', '--max-args', '--max-lines',
              '--max-procs', '--max-chars', '--arg-file', '--delimiter', '--process-slot-var'},
    'command': set(), 'exec': {'-a'}, 'nohup': set(),
    'time': {'-f', '-o', '--format', '--output'}, 'nice': {'-n', '--adjustment'},
    'timeout': {'-k', '-s', '--kill-after', '--signal'}, 'doas': {'-C', '-u'},
    'watch': {'-n', '--interval', '-q', '--equexit'},
    'parallel': {'-j', '--jobs', '-S', '--sshlogin', '-a', '--arg-file', '--delay'},
    'ssh': {'-' + flag for flag in 'BbcDEeFIiJLlmOoPpQRSWw'},
    'env': {'-u', '-C', '--unset', '--chdir'},
    'sudo': {'-u', '-g', '-C', '-D', '-h', '-p', '-T', '--user', '--group', '--chdir'},
}


def wrapped(program, rest, raw, shell, indirect, destructive_only):
    while rest and rest[0].startswith('-'):
        flag = rest.pop(0)
        if flag == '--':
            break
        if flag in option_values[program]:
            rest.pop(0)
    while rest and program in ('env', 'sudo') and '=' in rest[0]:
        rest.pop(0)
    if program in ('timeout', 'ssh') and rest:
        rest.pop(0)  # duration or host
    if not rest:
        return raw
    if program == 'parallel':
        for marker in (':::', '::::', ':::+', '::::+'):
            if marker in rest:
                rest = rest[:rest.index(marker)]
    if program in ('ssh', 'watch', 'parallel'):
        # These wrappers normally pass a joined command string to a shell.
        parse(' '.join(rest), destructive_only=destructive_only)
        return raw
    check(rest, raw[-len(rest):], shell, indirect or program == 'xargs', destructive_only=destructive_only)
    return raw[:-len(rest)]  # The nested command has already checked its own arguments.


def check(args, raw, shell, indirect=False, *, destructive_only=False):
    global refuse_step, refuse_upstream_question, saw_push
    name, *rest = args
    if pushes or destructive_git:
        strict_name = step_words.get(raw[0], name)
        strict_rest = [step_words.get(w, a) for w, a in zip(raw[1:], rest)]
    if pushes and not destructive_only:
        if '\0' in strict_name and 'push' in strict_rest:
            sys.exit(push_form_refusal)
        if os.path.basename(strict_name) == 'git' and check_push(strict_rest):
            saw_push = True
    if destructive_git:
        if destructive_only:
            strict_name = strict_name.replace(opaque_shell_word, '\0')
            strict_rest = [arg.replace(opaque_shell_word, '\0') for arg in strict_rest]
        check_destructive_git(strict_name, strict_rest)
    if role_check and not destructive_only:
        role_check(args, request_expansions and (indirect or any('\0' in step_words[w] for w in raw[1:])))
    if merge and not destructive_only:
        merge(args, shell)
    if link_check and not destructive_only:
        link_check(args, shell)
    if name == 'rm' and not destructive_only:
        sys.exit(bare)
    program = os.path.basename(name)
    if not destructive_only and (program == 'killall' or (
            program == 'pkill' and any(re.fullmatch(r'--full|-[A-Za-z]*f[A-Za-z]*', a) for a in rest))):
        sys.exit(pattern_kill)
    # Finish the walk so existing refusals take precedence.
    if steps and not destructive_only and unsafe_step(program, [step_words[w] for w in raw[1:]]):
        refuse_step = True
    if upstream_questions and not destructive_only and herdr_upstream_question(program, rest):
        refuse_upstream_question = True
    if program == 'claude' and not destructive_only:
        raw = check_plugins(rest, raw)
    if program == 'hc' and not destructive_only and rest[:1] == ['rm']:
        # Only one literal terminal or a loop variable, never a computed list.
        if len(rest) != 2 or not re.fullmatch(r'"?(?:\$\{?)?[A-Za-z0-9._/-]+\}?"?', raw[-1]):
            sys.exit(bare)
        return
    if program == 'git' and not destructive_only:
        while rest and rest[0].startswith('-'):
            if rest.pop(0) in ('-C', '-c', '--git-dir', '--work-tree', '--namespace', '--config-env'):
                rest.pop(0)
        if rest[:1] == ['rm']:
            if any(re.fullmatch(r'--force|-[A-Za-z]*f[A-Za-z]*', a) for a in rest[1:]):
                sys.exit('git rm --force discards uncommitted changes; use git rm without --force.')
            raw = raw[len(args) - len(rest) + 1:]
    elif program == 'docket' and (rest[:2] == ['dep', 'rm'] or rest[:3] == ['help', 'dep', 'rm']):
        raw = raw[args.index('rm') + 1:]
    elif program == 'find':
        start = 0
        for i, arg in enumerate(args):
            if i >= start and arg in ('-exec', '-execdir', '-ok', '-okdir'):
                end = next((j for j in range(i + 1, len(args)) if args[j] in (';', '+')), len(args))
                check(args[i + 1:end], raw[i + 1:end], shell, destructive_only=destructive_only)
                start = end + 1
    elif program in ('sh', 'bash', 'zsh', 'dash', 'ksh'):
        while rest and rest[0].startswith('-'):
            flag = rest.pop(0)
            if flag == '--':
                break
            if flag in ('-o', '-O', '--rcfile', '--init-file'):
                rest.pop(0)
            elif re.fullmatch('-[A-Za-z]*c[A-Za-z]*', flag):
                parse(rest[0], destructive_only=destructive_only)
                break
    elif program == 'eval':
        parse(' '.join(rest), destructive_only=destructive_only)
    elif program in option_values:
        raw = wrapped(program, rest, raw, shell, indirect, destructive_only)

    # Preserve the old conservative refusal for unquoted arguments, including
    # commands consumed by wrappers we don't recognize. Quoted data is exempt.
    if 'rm' in raw and not destructive_only:
        sys.exit(bare)


@cache
def parser_deadline():
    return time.monotonic() + PARSER_LIMIT


def parse(text, shell=True, *, destructive_only=False):
    # shfmt drops the opaque expansion marker when reparsing a shell string.
    indirect = request and shell and '\0' in text
    if destructive_git and shell:
        if destructive_only:
            text = text.replace('\0', opaque_shell_word)
        elif '\0' in text:
            # Preserve opaque words for this rule without changing what the other guards parse.
            parse(text, destructive_only=True)
    source = text.encode()
    for dialect in ('bash', 'zsh'):
        # Nested shell strings and the second dialect share one limit, so they cannot multiply the wait.
        remaining = parser_deadline() - time.monotonic()
        if remaining <= 0:
            raise subprocess.TimeoutExpired('shfmt', PARSER_LIMIT)
        try:
            tree = subprocess.check_output(['shfmt', '-ln', dialect, '--to-json'], input=source, timeout=remaining,
                                           cwd=hook_dir, stderr=subprocess.DEVNULL)
            break
        except FileNotFoundError:
            global shfmt_missing
            shfmt_missing = True
            raise
        except subprocess.CalledProcessError:
            if dialect == 'zsh':
                raise

    global request_expansions
    if request and not shell:
        request_expansions = role_commands.request_source(source, tree)

    # object_hook sees every simple command, including those in substitutions,
    # pipelines and compound statements. shfmt offsets count bytes, not characters.
    def visit(node):
        if node.get('Type') == 'CallExpr' and node.get('Args'):
            args = node['Args']
            raw = [source[a['Pos']['Offset']:a['End']['Offset']].decode() for a in args]
            if steps or request_expansions or pushes or destructive_git:
                step_words.update((w, word(a['Parts'], strict=True)) for w, a in zip(raw, args))
            check([word(a['Parts']) for a in args], raw, shell, indirect, destructive_only=destructive_only)
        return node

    if json.loads(tree, object_hook=visit).get('Type') != 'File':
        raise ValueError


merge = None
link_check = None
role_check = None
request = request_expansions = False
plugins = False
steps = refuse_step = False
pushes = saw_push = shfmt_missing = False
destructive_git = False
other_triggers = False
upstream_questions = refuse_upstream_question = False
step_words = {}
try:
    with open(3) as stream:
        payload = json.load(stream)
    tool = payload['tool_input']
    command = tool.get('command') or tool['cmd']
    plain = command.replace('\\\n', '').translate(str.maketrans('', '', "'\"\\"))
    # Literal words may be split across quotes. Computed subcommands also need inspection.
    cwd = payload.get('cwd') or os.getcwd()
    if re.search(r'\bgh\b', plain) and ('merge' in plain or '$' in plain or '`' in plain):
        import runpy
        approval = runpy.run_path(str(hook_dir / 'merge-approval.py'))
        enforce = (Path.home() / '.config/docket/require-merge-approval').is_file()
        merge = approval['checker'](command, cwd, enforce)
    plugins = bool(re.search(r'\bclaude\b', plain) and re.search(r'\bplugins?\b', plain))
    steps = '--machine' in plain and 'step' in plain and ('docket' in plain or 'ask.py' in plain)
    # Cheap candidate filters only. The walk distinguishes commands from quoted data.
    upstream_questions = ('herdr' in plain.lower() and ('--title' in plain or '--ask' in plain)
                          and all(token in plain for token in ('docket', 'question', 'new')))
    request = 'owner-request' in plain
    if request or '[instruction ' in plain or 'instruct.py' in plain or 'HC_TERMINAL_ID' in os.environ and (
            'launch.py' in plain or 'closeout.py' in plain or
            ('hc' in plain and re.search(r'\b(run|send|keys|kill|rm)\b', plain)) or
            ('docket' in plain and re.search(r'\b(hold|release|step|close|update)\b', plain)) or
            ('git' in plain and 'push' in plain) or ('gh' in plain and 'pr' in plain)):
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(hook_dir))
        import role_commands
        role_check = role_commands.checker(payload.get('cwd') or os.getcwd(), request)
    import link_guard
    if re.search(r'\bpush\b|closeout', plain) and link_guard.links_possible():
        link_check = link_guard.checker(cwd, command)
    pushes = bool(re.search(r'\bgit\b', plain) and re.search(r'\bpush\b', plain))
    git_named = bool(re.search(r'\bgit\b', plain))
    subcommand_named = bool(destructive_git_pattern.search(plain))
    has_expansion = '$' in plain or '`' in plain
    destructive_git = (git_named and subcommand_named) or (has_expansion and (git_named or subcommand_named))
    other_triggers = bool(role_check or merge or link_check or plugins or steps or upstream_questions
                          or re.search(r'\b(rm|pkill|killall)\b', plain))
    if pushes or other_triggers or destructive_git:
        parse(command, shell=False)
    if refuse_step:
        sys.exit(step_refusal)
    if refuse_upstream_question:
        sys.exit(upstream_question_refusal)
    if saw_push:
        sys.exit(10)
except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError, TypeError, RecursionError) as error:
    if destructive_git:
        check_destructive_git_fallback(command)
        if not (pushes or other_triggers):
            if shfmt_missing:
                sys.exit(0)
            sys.exit('could not parse shell command for destructive Git checks.')
    if shfmt_missing and pushes and not (request or merge or plugins or steps):
        if other_triggers:
            print('could not parse shell command for removal checks.')
            sys.exit(12)
        sys.exit(11)
    if request:
        sys.exit(role_commands.REQUEST_REFUSAL)
    if merge:
        approval['refuse']('Cannot parse command. Use gh pr merge with a literal PR URL.')
    if plugins:
        sys.exit(plugin_refusal)
    if steps:
        sys.exit(step_refusal)
    if pushes:
        sys.exit('could not parse shell command for push checks.')
    if isinstance(error, subprocess.TimeoutExpired):
        sys.exit(parser_timeout)
    sys.exit('could not parse shell command for removal checks.')
PY
}
status=0
reason="$(check_shell_command)" || status=$?
if [[ $status == 10 ]]; then
  # In a repo that uses docket, the branch name carries its ticket id (question docket-q-e08a7bc3400bafb7).
  if ! reason="$("$python" -I "$(dirname "$0")/branch-ticket.py" <<<"$input" 2>&1)"; then
    block "${reason:-could not check the branch name for a ticket id.}"
  fi
elif [[ $status == 11 || $status == 12 ]]; then
  check_push_fallback
  if [[ $status == 12 ]]; then
    block "${reason:-could not check shell command for removal.}"
  fi
elif [[ $status != 0 ]]; then
  block "${reason:-could not check shell command for removal.}"
fi

exit 0
