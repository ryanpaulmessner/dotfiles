#!/usr/bin/env bash
if ! command -v hc >/dev/null 2>&1; then
  printf '  ⏭️  Herdr contract: hc is not on PATH\n'
  exit 0
fi

skills_dir=${SKILLS_DIR:-$HOME/dev/utils/skills}
[[ -n ${SKILLS_DIR:-} || -d $skills_dir ]] || skills_dir=$HOME/dev/skills
contract=$skills_dir/skills/dispatch/scripts/hc-contract.py
if [[ ! -f $contract ]]; then
  printf '  ⏭️  Herdr contract: missing check script in skills checkout %s (set SKILLS_DIR)\n' "$skills_dir"
  exit 0
fi

if output=$(python3 -B "$contract" 2>&1); then
  printf '  ✅ Herdr contract: %s\n' "$output"
else
  printf '  ❌ Herdr contract: %s\n' "$output"
  exit 1
fi
