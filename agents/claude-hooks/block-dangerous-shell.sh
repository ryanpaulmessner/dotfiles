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
# `hc rm <terminal>` removes a finished Herdr terminal, not a file: drop that exact form before the check.
# The terminal may be a shell variable (`hc rm $t` in a loop).
without_hc_rm="$(sed -E 's/(^|[;&|[:space:]])hc[[:space:]]+rm[[:space:]]+"?(\$\{?)?[A-Za-z0-9._\/-]+\}?"?([[:space:]]*($|[;&|]))/\1\3/g' <<<"$command")"
# `git rm` removes tracked files, which git can restore: allow it, except with --force, which discards
# uncommitted changes.
if grep -Eq '(^|[;&|[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+rm([[:space:]][^;&|]*)?[[:space:]](--force|-[A-Za-z]*f[A-Za-z]*)([[:space:]]|$)' <<<"$command"; then
  block "git rm --force discards uncommitted changes; use git rm without --force."
fi
without_hc_rm="$(sed -E 's/(^|[;&|[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+rm([[:space:]]|$)/\1git-rm\3/g' <<<"$without_hc_rm")"
# `docket dep rm` removes a dependency, not a file. Allow its `docket help dep rm` page too.
without_hc_rm="$(sed -E 's/(^|[;&|[:space:]])(([^[:space:];&|]*\/)?docket[[:space:]]+(help[[:space:]]+)?dep)[[:space:]]+rm([[:space:]]|$)/\1\2-rm\5/g' <<<"$without_hc_rm")"
if grep -Eq '(^|[;&|[:space:]])rm([[:space:]]|$)' <<<"$without_hc_rm"; then
  block "bare rm is blocked; use /usr/bin/rm only for explicit, intentional throwaway deletes."
fi

exit 0
