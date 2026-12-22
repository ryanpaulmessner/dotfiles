#!/usr/bin/env bash
set -euo pipefail

python="$("$(dirname "$0")/hook-python.sh" --resolve)" || exit 2
input="$(cat)"
command="$(printf '%s' "$input" | jq -r '.tool_input.command // .tool_input.cmd // ""')"
cwd="$(printf '%s' "$input" | jq -r '.cwd // ""')"
[[ -n $cwd && -d $cwd ]] || cwd="$PWD"

[[ -z $command ]] && exit 0

if [[ $command == *git*commit* ]]; then
  if ! reason="$("$python" -I "$(dirname "$0")/lint-approval.py" <<<"$input" 2>&1)"; then
    printf 'BLOCKED: %s\n' "${reason:-could not check work email and lint approval.}" >&2
    exit 2
  fi
fi

if ! grep -Eq '(^|[;&|([:space:]])git[[:space:]].*commit' <<<"$command"; then
  exit 0
fi

# Resolve which repo each `git commit` targets: `cd <dir>` earlier in the command, `git -C <dir>`, else the
# tool call's cwd. Checking the hook's own cwd instead let commits in other repos through unchecked.
# Prints one line per commit: <dir><TAB><1 if -a/--all else 0>.
targets="$(
  CMD="$command" BASE="$cwd" "$python" -I - <<'PY'
import os, re, shlex
cmd, base = os.environ["CMD"], os.environ["BASE"]
def resolve(path, cur):
    path = os.path.expandvars(os.path.expanduser(path))
    return os.path.normpath(path if os.path.isabs(path) else os.path.join(cur, path))
try:
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    tokens = list(lex)
except ValueError:
    tokens = cmd.split()
segments, seg = [], []
for tok in tokens:
    if tok in ("&&", "||", ";", "|", "&", "(", ")"):
        segments.append(seg); seg = []
    else:
        seg.append(tok)
segments.append(seg)
cur = base
for seg in segments:
    if not seg:
        continue
    if seg[0] in ("cd", "pushd"):
        cur = resolve(seg[1] if len(seg) > 1 else "~", cur)
        continue
    i = 0
    while i < len(seg) and (seg[i] == "env" or re.match(r'[A-Za-z_][A-Za-z_0-9]*=', seg[i])):
        i += 1
    if i == len(seg) or seg[i] != "git":
        continue
    i, target = i + 1, cur
    while i < len(seg) and seg[i].startswith("-"):
        if seg[i] == "-C" and i + 1 < len(seg):
            target = resolve(seg[i + 1], target); i += 2
        elif seg[i] in ("-c", "--config-env") and i + 1 < len(seg):
            i += 2
        else:
            i += 1
    if i < len(seg) and seg[i] == "commit":
        rest = seg[i + 1:]
        all_flag = any(a == "--all" or (a.startswith("-") and not a.startswith("--") and "a" in a[1:]) for a in rest)
        print(f"{target}\t{1 if all_flag else 0}")
PY
)"
[[ -z $targets ]] && exit 0

block() {
  printf 'BLOCKED: staged diff in %s appears to contain %s. Remove it before committing.\n' "$1" "$2" >&2
  exit 2
}

# Keep this guard deterministic and explainable. It catches obvious secret material and local machine paths
# in added lines only; full historical leak scanning belongs to repo-specific tools like gitleaks.
# Keep inherited Git overrides and their include files out of the staged-content probes.
unset GIT_CONFIG_COUNT GIT_CONFIG_PARAMETERS GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG
while IFS=$'\t' read -r repo all_flag; do
  git -C "$repo" rev-parse --is-inside-work-tree >/dev/null 2>&1 || continue
  if [[ $all_flag == 1 ]]; then
    staged="$(GIT_OPTIONAL_LOCKS=0 git -C "$repo" -c diff.autoRefreshIndex=false diff HEAD --no-ext-diff 2>/dev/null || git -C "$repo" diff --cached --no-ext-diff || true)"
  else
    staged="$(git -C "$repo" diff --cached --no-ext-diff || true)"
  fi
  [[ -z $staged ]] && continue
  added="$(printf '%s\n' "$staged" | grep -E '^\+' | grep -Ev '^\+\+\+' || true)"

  grep -Eiq '(BEGIN (OPENSSH|RSA|DSA|EC|PGP) PRIVATE KEY|PRIVATE KEY-----)' <<<"$added" && block "$repo" "private key material"
  grep -Eiq '((api|access|secret|private|auth)[_-]?(key|token|secret|password)[[:space:]]*[:=][[:space:]]*["'\'']?[A-Za-z0-9_./+=-]{16,})' <<<"$added" && block "$repo" "an obvious secret assignment"
  # Any file under ~/.ssh in any spelling, except files that are routinely public.
  # shellcheck disable=SC2016 # the pattern matches the literal text $HOME, unexpanded
  ssh_paths="$(grep -Eo '(~|\$HOME|\$\{HOME\}|/home/[^/[:space:]]+)/\.ssh/[^[:space:]"'\''`)]+' <<<"$added" || true)"
  ssh_paths="$(grep -Ev '/\.ssh/(config|known_hosts|authorized_keys|[^/]+\.pub)$' <<<"$ssh_paths" || true)"
  [[ -n $ssh_paths ]] && block "$repo" "a local SSH secret path ($(head -1 <<<"$ssh_paths"))"
  grep -Eq '/mnt/c/Users/[^/[:space:]]+/' <<<"$added" && block "$repo" "a local Windows user path"
done <<<"$targets"

exit 0
