## Summary

```diff
- In the docket repo, any commit touching any file under scripts/ stopped the agent to ask for
- your lint approval, including new helper scripts that set no quality bar.
+ Under scripts/, only the four scripts that are the bar need your approval:
+ gate.sh, lint_floor.py, guard-text.sh and guard_text.py.
+ Every other protection is exactly as before.
```

Still protected, unchanged: everything under `guard/`, `.cargo/` and the GitHub workflows; `deny.toml`,
`clippy.toml`, `rustfmt.toml`, toolchain and mise files at any depth; the lint tables and profile checks in
every `Cargo.toml`. The list was agreed with the docket coordinator and is now written out in `AGENTS.md`.

## Try it

Nothing for you to run. After merge, an agent in docket can commit a new file under `scripts/mac/` without a
question; a change to `scripts/gate.sh` still stops and asks you.

## Evidence

**Before:** adding `scripts/mac/setup.sh` in a scratch clone of docket was refused pending your approval.

**After**, the branch's commit guard on the same clone:

```
add scripts/mac/setup.sh   -> exit 0, commit made
modify scripts/gate.sh     -> BLOCKED: This commit changes docket lint configuration: scripts/gate.sh.
                              That needs owner approval through a docket question.
```

- The refusal text and fingerprint for `scripts/gate.sh` are byte for byte the same as before the change, so
  approvals you have already given for protected files still match.
- 28 focused tests: add, modify, delete and both rename directions for each of the four scripts, lookalike
  paths, and a file replacing the `scripts` folder itself. The new allow cases failed before the change.
- `python3 -B -m unittest discover -s agents/claude-hooks` (171 tests) and `task ci:run` pass.

**Not verified:** the live hook after merge (probed at close-out), macOS. One consequence: a past approval
that covered a mixed change (ordinary scripts plus protected files) no longer matches and would be asked
again for the protected part.

## Merge Danger

**Door:** two-way. Revert restores the whole-folder rule.

**Blast Radius:** agent commits in the docket repo only. If one of the four scripts starts calling a new
helper script, changes to that helper are not protected; the list has to be extended then. No registered
command changes; nothing to re-register or restart.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
