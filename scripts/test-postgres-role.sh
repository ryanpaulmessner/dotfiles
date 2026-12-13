#!/usr/bin/env bash
# Run from the repo root on Omarchy. Only the doubles see the simulated terminal.
set -eu
sandbox=$(mktemp -d)
trap '/usr/bin/rm -rf "$sandbox"' EXIT
export PATH="$sandbox:$PATH" CALLS="$sandbox/calls"
cat >"$sandbox/psql" <<'EOF'
#!/bin/bash
[[ -f $CALLS ]] && exit 0
echo "FATAL:  role \"$(id -un)\" does not exist" >&2
exit 2
EOF
cat >"$sandbox/sudo" <<'EOF'
#!/bin/bash
echo "$*" >>"$CALLS"
EOF
chmod +x "$sandbox"/{sudo,psql}

if output=$(task install:postgres-role </dev/null 2>&1); then exit 1; fi
[[ $output == *'your own terminal for sudo: task install:postgres-role'* ]]
warning=$(bash scripts/postgres-role.sh doctor </dev/null)
[[ $warning == *'⚠️'*'task install:postgres-role'* && ! -e $CALLS ]]

script -qec 'task install:postgres-role' /dev/null </dev/null
output=$(task install:postgres-role </dev/null)
[[ $output == *'already exists'* ]]
[[ $(<"$CALLS") == "-u postgres createuser --createdb -- $(id -un)" ]]
