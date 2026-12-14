#!/usr/bin/env bash
set -euo pipefail

input="$(cat)"
command="$(printf '%s' "$input" | jq -r '.tool_input.command // .tool_input.cmd // ""')"

block() {
  printf 'BLOCKED: %s\nCommand: %s\n' "$1" "$command" >&2
  exit 2
}

[[ -z $command ]] && exit 0
python3 -I "$(dirname "$0")/docket-owner.py" <<<"$input" 2>/dev/null || {
  if [[ $? == 3 ]]; then
    block 'The guard could not tell where this script writes. Write the file with the file tool or split the command so the destination is a literal path.'
  fi
  block 'Owner action or unclear target: ask the owner through a docket question.'
}

# Even the executable name can be split across quoted fragments.
if [[ -f ${HOME:-}/.config/docket/require-merge-approval ]]; then
  if ! reason="$(python3 -I "$(dirname "$0")/merge-approval.py" <<<"$input" 2>&1)"; then
    block "${reason:-could not check merge approval.}"
  fi
fi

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
  if ! reason="$(python3 -I "$(dirname "$0")/branch-ticket.py" <<<"$input" 2>&1)"; then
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
  python3 -I - "$0" 3<<<"$command" 2>&1 <<'PY'
import json
import os
from pathlib import Path
import re
import subprocess
import sys

hook_dir = Path(sys.argv[1]).resolve().parent
bare = 'bare rm is blocked; use /usr/bin/rm only for explicit, intentional throwaway deletes.'


def word(parts, quoted=False):
    # Keep expansions opaque. The AST walk visits executable substitutions separately.
    result = ''
    for part in parts:
        kind = part['Type']
        if kind == 'Lit':
            escapes = r'\\([$`"\\])' if quoted else r'\\(.)'
            result += re.sub(escapes, r'\1', part['Value'])
        elif kind == 'SglQuoted':
            result += part.get('Value', '')
        elif kind == 'DblQuoted':
            result += word(part.get('Parts', []), True)
        else:
            result += '\0'
    return result


# These programs take a command after options. Consume option values only for
# the program that defines them (e.g. -n takes a value in xargs but not sudo).
option_values = {
    'xargs': {'-n', '-I', '-L', '-P', '-s', '-a', '-d', '-E', '--max-args', '--max-lines',
              '--max-procs', '--max-chars', '--arg-file', '--delimiter', '--process-slot-var'},
    'command': set(), 'exec': {'-a'}, 'nohup': set(),
    'env': {'-u', '-C', '--unset', '--chdir'},
    'sudo': {'-u', '-g', '-C', '-D', '-h', '-p', '-T', '--user', '--group', '--chdir'},
}


def check(args, last):
    name, *rest = args
    if name == 'rm':
        sys.exit(bare)
    program = os.path.basename(name)
    if program == 'hc' and rest[:1] == ['rm']:
        # Only one literal terminal or a loop variable, never a computed list.
        if len(rest) != 2 or not re.fullmatch(r'"?(?:\$\{?)?[A-Za-z0-9._/-]+\}?"?', last):
            sys.exit(bare)
    elif program == 'git':
        while rest and rest[0].startswith('-'):
            if rest.pop(0) in ('-C', '-c', '--git-dir', '--work-tree', '--namespace', '--config-env'):
                rest.pop(0)
        if rest[:1] == ['rm'] and any(re.fullmatch(r'--force|-[A-Za-z]*f[A-Za-z]*', a) for a in rest[1:]):
            sys.exit('git rm --force discards uncommitted changes; use git rm without --force.')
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
        while rest and rest[0].startswith('-'):
            flag = rest.pop(0)
            if flag == '--':
                break
            if flag in option_values[program]:
                rest.pop(0)
        while rest and program in ('env', 'sudo') and '=' in rest[0]:
            rest.pop(0)
        if rest:
            check(rest, last)


def parse(text):
    source = text.encode()
    tree = subprocess.check_output(['shfmt', '-ln', 'bash', '--to-json'], input=source,
                                   cwd=hook_dir, stderr=subprocess.DEVNULL)

    # object_hook sees every simple command, including those in substitutions,
    # pipelines and compound statements. shfmt offsets count bytes, not characters.
    def visit(node):
        if node.get('Type') == 'CallExpr' and node.get('Args'):
            args = node['Args']
            last = args[-1]
            raw = source[last['Pos']['Offset']:last['End']['Offset']].decode()
            check([word(a['Parts']) for a in args], raw)
        return node

    if json.loads(tree, object_hook=visit).get('Type') != 'File':
        raise ValueError


try:
    with open(3) as stream:
        command = stream.read()
    if 'rm' in command.translate(str.maketrans('', '', "'\"\\\n")):
        parse(command)
except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError, TypeError, RecursionError):
    sys.exit('could not parse shell command for removal checks.')
PY
)"; then
  block "${reason:-could not check shell command for removal.}"
fi

exit 0
