# dot-7zo.16 — round 2

`2b0f9370f930175bb096bd101242382b2b4abbfa` fixes the regression. The previous scan treated every expansion before a recognized command as a computed command. It now skips `-R`, `--repo` and `--hostname` values and attached flag values when checking subcommand positions. Original arguments remain available for merge validation.

Red: the wrapper refused `gh -R "$R" pr view 5`. Four everyday cases failed in the new test and the variable-repo merge gave the wrong refusal reason. Green: all ten non-merge cases pass with the switch enabled and no approvals. `gh -R "$R" pr merge 42` returns 2 (Ambiguous repository); a computed action after the flag still returns 2 (Use literal subcommands).

`357848873dbd0d2e6169d25762091c2b6dc789e6` removes the unnecessary backslash in `:\/` at `agents/claude-hooks/block-dangerous-shell.sh:50`. GNU grep warned because `/` isn't an ERE delimiter. Inert wrapper probes verified `git checkout :/`, `git restore :/` and `git restore .` remain blocked; single-file restore and the reported view command pass with empty stderr. No warnings in those probes.

## Verification

`python3 ~/dev/utils/docket/.agents/skills/verify-merge/verify-merge.py "$PWD/agents/claude-hooks" ~/dev/utils/skills/pi/house-guard/index.ts` exited 0 (11 Rust tests passed). Pi used the worktree hooks via `HOUSE_GUARD_HOOKS_DIR`.

```text
437 file sets (12 approve, 201 invalid), 136 command checks (4 conservative denials); 0 discrepancies
```

`HOUSE_GUARD_HOOKS_DIR="$PWD/agents/claude-hooks" node ~/dev/utils/skills/pi/house-guard/test.ts`: 91 checks, all ok. `docket check`, `git diff --check`, `task ci:run` and both commits' hooks passed. Final gate tail:

```text
Ran 8 tests in 0.556s

OK
✅ All CI checks passed
```

No installation or publication. Only pre-existing `.pi/` is untracked.

Coordinator lesson ticket handoff (main checkout only): check built in `agents/claude-hooks/test_merge_approval.py`, run by CI. Blocks treating a flag value as a command: `gh -R "$R" pr view 5` must pass while `gh -R "$R" pr merge 42` must not.
