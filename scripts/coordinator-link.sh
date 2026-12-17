#!/usr/bin/env bash
# link: put the skills repo's coordinator-start on PATH. check: verify the shell finds that copy.
set -eu

# Use the installed skill, not a skills checkout, so the link follows whichever copy is in use.
launcher="$HOME/.claude/skills/dispatch/scripts/coordinator-start"
link="$HOME/.local/bin/coordinator-start"

if [[ ! -x $launcher ]]; then
  echo "  ⚠️  coordinator-start: the dispatch skill is not installed; coord will not work"
  exit 0
fi

case "${1:-}" in
  link)
    if [[ -e $link && ! -L $link ]]; then
      echo "⚠️  Not linking coordinator-start: $link is a real file. Move it away and re-run." >&2
      exit 0
    fi
    mkdir -p "$(dirname "$link")"
    ln -s -f -n "$launcher" "$link"
    ;;
  check)
    found="$(command -v coordinator-start || true)"
    if [[ -z $found ]]; then
      echo "  ❌ coordinator-start: NOT FOUND (run 'task dot:symlink' and check that ~/.local/bin is on PATH)"
      exit 1
    elif [[ ! $found -ef $launcher ]]; then
      echo "  ❌ coordinator-start: $found is not the installed skill's copy (run 'task dot:symlink')"
      exit 1
    fi
    echo "  ✅ coordinator-start: $found"
    ;;
  *)
    echo "usage: $0 link|check" >&2
    exit 2
    ;;
esac
