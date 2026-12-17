#!/usr/bin/env bash
set -eu

if ! command -v psql >/dev/null; then
  echo '  Skipping Postgres role: psql not installed'
  exit 0
fi

# Check the local default cluster, not an app's connection settings.
unset PGHOST PGHOSTADDR PGPORT PGSERVICE
login=$(id -un)
if result=$(LC_ALL=C psql -Xw -U "$login" -d postgres -Atc 'SELECT 1' 2>&1); then
  echo "  ✅ Postgres role $login already exists; no changes"
  exit 0
fi

if [[ $result != *"role \"$login\" does not exist"* ]]; then
  echo "  ⚠️  Cannot check local Postgres role: $result"
  exit 0
fi

if [[ ${1:-} != install || ! -t 0 ]]; then
  echo '  ⚠️  Postgres role missing. Run in your own terminal for sudo: task install:postgres-role'
  [[ ${1:-} == doctor ]] && exit 0
  exit 1
fi
sudo -u postgres createuser --createdb -- "$login"
echo "  ✅ Created Postgres role $login with CREATEDB"
