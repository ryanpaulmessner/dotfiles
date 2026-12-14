#!/usr/bin/env bash
set -euo pipefail

if ((EUID == 0 || UID == 0)); then
  echo 'Run this guide as your regular user, without sudo.'
  exit 1
fi

printf '\n[1/8] Check the tools for your first backup.\n'
for tool in restic rsync; do
  if ! command -v "$tool" >/dev/null; then
    printf 'Missing %s. Run this command, then restart the guide:\nsudo pacman -S %s\n' "$tool" "$tool"
    exit 1
  fi
done
restic version
printf 'Found rsync. You can stop at any prompt and rerun this guide.\n'
printf 'Read your private backup settings and identify the mounted drives? [y/N] '
read -r reply || exit 0
case ${reply,,} in
  y | yes) ;;
  *)
    echo 'Paused before reading settings.'
    exit 0
    ;;
esac

cd -- "$(dirname -- "$0")/.."
exec python3 -IBu backup/first_run.py
