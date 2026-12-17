#!/bin/bash
# Homebrew's versioned binary works even when /usr/bin/python3 comes first.
minimum=3.14
failure=2
if [[ $1 == --stop ]]; then
  # Exit 2 would block every turn end before the hook can check stop_hook_active.
  failure=1
  shift
fi
for python in "python$minimum" python3; do
  version=$("$python" -I --version 2>/dev/null) || continue
  [[ $version =~ ^Python\ ([0-9]+)\.([0-9]+)\. ]] || continue
  major=${BASH_REMATCH[1]}
  minor=${BASH_REMATCH[2]}
  if ((major > ${minimum%.*} || (major == ${minimum%.*} && minor >= ${minimum#*.}))); then
    if [[ $1 == --resolve ]]; then
      printf '%s\n' "$python"
      exit 0
    fi
    exec "$python" -I "$@"
  fi
done
printf 'Guards need Python %s or newer; run task install, then task doctor.\n' "$minimum" >&2
exit "$failure"
