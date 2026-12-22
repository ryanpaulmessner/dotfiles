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

# Exact destructive git operations. Keep this small; judgment-heavy git policy stays in AGENTS.md.
# Agents may push a named feature branch to the same name: `git push [-u] <remote> <branch>:<branch>`.
# The destination must be spelled out: with push.default=tracking/upstream, `git push origin <branch>`
# goes to the branch's upstream, which can be main. Everything else is blocked: main/master, HEAD, a bare
# push, force, delete, --all, --mirror, --tags, a '+' refspec, or a destination that differs from the source.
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
if grep -Eq '(^|[;&|[:space:]])git[[:space:]]+reset[[:space:]]+--hard([[:space:]]|$)' <<<"$command"; then
  block "git reset --hard destroys worktree state."
fi
if grep -Eq '(^|[;&|[:space:]])git[[:space:]]+clean[[:space:]]+.*-[[:alnum:]]*f' <<<"$command"; then
  block "git clean with force can delete untracked work."
fi
if grep -Eq '(^|[;&|[:space:]])git[[:space:]]+branch[[:space:]]+-D([[:space:]]|$)' <<<"$command"; then
  block "git branch -D force-deletes branches."
fi
if grep -Eq '(^|[;&|[:space:]])git[[:space:]]+(checkout|restore)[[:space:]]+(\.|:/|--source[=[:space:]])' <<<"$command"; then
  block "broad git checkout/restore can discard local changes."
fi

# Root AGENTS.md says rm is aliased to trash in the human shell. In agent shells, block bare rm so deletes
# are explicit and reviewable. /usr/bin/rm remains possible when the user really asked for removal.
# Parse from the hook directory so mise/asdf finds the pinned shfmt even outside this repo.
if ! reason="$(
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
# One limit for every parse in this run. docket-owner.py's worst passing case (4 s docket query,
# 3 s parser) plus this and start-up stays well inside the 15-second hook budget.
PARSER_LIMIT = 3
parser_timeout = (f'the shell parser (shfmt) did not answer within {PARSER_LIMIT} seconds; '
                  'the removal check refuses what it cannot parse.')
bare = 'bare rm is blocked; use /usr/bin/rm only for explicit, intentional throwaway deletes.'
plugin_refusal = 'leave Claude plugin installs to the owner, with no sessions open'
pattern_kill = ('pkill -f, pkill --full and killall match processes by name or command line; '
                'stop a process by its recorded PID with kill <pid>.')

step_refusal = 'Use one short tracked command on that machine, or ticket it first.'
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


def wrapped(program, rest, raw, shell, indirect):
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
        parse(' '.join(rest))
        return raw
    check(rest, raw[-len(rest):], shell, indirect or program == 'xargs')
    return raw[:-len(rest)]  # The nested command has already checked its own arguments.


def check(args, raw, shell, indirect=False):
    global refuse_step, refuse_upstream_question
    if role_check:
        role_check(args, request_expansions and (indirect or any('\0' in step_words[w] for w in raw[1:])))
    if merge:
        merge(args, shell)
    name, *rest = args
    if name == 'rm':
        sys.exit(bare)
    program = os.path.basename(name)
    if program == 'killall' or (program == 'pkill' and any(re.fullmatch(r'--full|-[A-Za-z]*f[A-Za-z]*', a) for a in rest)):
        sys.exit(pattern_kill)
    # Finish the walk so existing refusals take precedence.
    if steps and unsafe_step(program, [step_words[w] for w in raw[1:]]):
        refuse_step = True
    if upstream_questions and herdr_upstream_question(program, rest):
        refuse_upstream_question = True
    if program == 'claude':
        raw = check_plugins(rest, raw)
    if program == 'hc' and rest[:1] == ['rm']:
        # Only one literal terminal or a loop variable, never a computed list.
        if len(rest) != 2 or not re.fullmatch(r'"?(?:\$\{?)?[A-Za-z0-9._/-]+\}?"?', raw[-1]):
            sys.exit(bare)
        return
    if program == 'git':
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
                check(args[i + 1:end], raw[i + 1:end], shell)
                start = end + 1
    elif program in ('sh', 'bash', 'zsh', 'dash', 'ksh'):
        while rest and rest[0].startswith('-'):
            flag = rest.pop(0)
            if flag == '--':
                break
            if flag in ('-o', '-O', '--rcfile', '--init-file'):
                rest.pop(0)
            elif re.fullmatch('-[A-Za-z]*c[A-Za-z]*', flag):
                parse(rest[0])
                break
    elif program == 'eval':
        parse(' '.join(rest))
    elif program in option_values:
        raw = wrapped(program, rest, raw, shell, indirect)

    # Preserve the old conservative refusal for unquoted arguments, including
    # commands consumed by wrappers we don't recognize. Quoted data is exempt.
    if 'rm' in raw:
        sys.exit(bare)


@cache
def parser_deadline():
    return time.monotonic() + PARSER_LIMIT


def parse(text, shell=True):
    # shfmt drops the opaque expansion marker when reparsing a shell string.
    indirect = request and shell and '\0' in text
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
            if steps or request_expansions:
                step_words.update((w, word(a['Parts'], strict=True)) for w, a in zip(raw, args))
            check([word(a['Parts']) for a in args], raw, shell, indirect)
        return node

    if json.loads(tree, object_hook=visit).get('Type') != 'File':
        raise ValueError


merge = None
role_check = None
request = request_expansions = False
plugins = False
steps = refuse_step = False
refuse_upstream_question = False
step_words = {}
try:
    with open(3) as stream:
        payload = json.load(stream)
    tool = payload['tool_input']
    command = tool.get('command') or tool['cmd']
    plain = command.replace('\\\n', '').translate(str.maketrans('', '', "'\"\\"))
    # Literal words may be split across quotes. Computed subcommands also need inspection.
    if (re.search(r'\bgh\b', plain) and ('merge' in plain or '$' in plain or '`' in plain)
            and (Path.home() / '.config/docket/require-merge-approval').is_file()):
        import runpy
        approval = runpy.run_path(str(hook_dir / 'merge-approval.py'))
        merge = approval['checker'](command, payload.get('cwd') or os.getcwd())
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
    if role_check or merge or plugins or steps or upstream_questions or re.search(r'\b(rm|pkill|killall)\b', plain):
        parse(command, shell=False)
    if refuse_step:
        sys.exit(step_refusal)
    if refuse_upstream_question:
        sys.exit(upstream_question_refusal)
except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError, TypeError, RecursionError) as error:
    if request:
        sys.exit(role_commands.REQUEST_REFUSAL)
    if merge:
        approval['refuse']('Cannot parse command. Use gh pr merge with a literal PR URL.')
    if plugins:
        sys.exit(plugin_refusal)
    if steps:
        sys.exit(step_refusal)
    if isinstance(error, subprocess.TimeoutExpired):
        sys.exit(parser_timeout)
    sys.exit('could not parse shell command for removal checks.')
PY
)"; then
  block "${reason:-could not check shell command for removal.}"
fi

exit 0
