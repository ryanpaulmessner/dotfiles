# dot-vu4 fix round 1 report

## Summary

```text
read_inventory()
  validate: exact key set, config and data_root paths, value patterns, no . or ..   (unchanged)
- reject the answer if any MINIMUM entry is missing
+ result[key] = set(values) | minimum      # a short answer is accepted and topped up
```

Tickets: dot-vu4

An older docket's shorter `guard paths` answer is now accepted, so docket commands keep working on that machine. Every built-in record is still protected, because `MINIMUM` is always added. The comment above `MINIMUM` now says this.

## Evidence

- **New test `test_answer_before_signed_approval`:** the live stub answer with `signed-approval`, `docket/questions` and `docket/steps` removed. `docket ready` and `docket future act` pass, the latter being an action only the live answer knows. Writes into `~/.local/share/docket/signed-approval/a`, and into `<repo>/.git/docket/steps/a` from a linked worktree, are refused. `touch README.md` passes.
- **Updated test `test_missing_legacy_protections_use_minimum`:** before, it expected each docket command to be refused with `task docket:install` when a key's list was empty. Now, with the key emptied, each command is still refused with the ordinary owner refusal, and `docket ready` passes, which proves the answer is accepted. Write expectations are unchanged. No other existing test expected a short answer to fall back. I checked with a grep for `MINIMUM`, `issubset` and `legacy` across `agents/claude-hooks/*.py`.
- **Red, then green:** with only the test changes applied, `docket-owner.py` stashed back to 8bbdb40, the two tests gave `FAILED (failures=10)`: 6 for `docket ready`, plus `docket future act`, `docket unknown --owner`, `docket ui send go` and `docket build-limit 3 --owner`, all refused with "run task docket:install". After the fix the shell, file-write, merge and roles suites pass: 123 tests OK.
- **Gates at HEAD 809f6215a553ab09438339d632a76da9ab96abd8**, run in order and recorded with `closeout.py gate dot-vu4` (`check_gate dot-vu4: ok`, `gates fix/dot-vu4-guard-fallback: ok`):
  1. `nice -n 19 task --concurrency 4 ci:hooks`: `Ran 197 tests ... OK`
  2. `nice -n 19 task --concurrency 4 ci:run`: `✅ All CI checks passed`
- `git status --short` shows only `.pi/`, the pre-existing pi harness log.

Commits this round: 0800101 fix and tests; 809f621 removes an unverified claim from a test comment, that docket's questions and steps entries arrived with PR 352.

## Merge Danger

**Door:** two-way

**Blast Radius:** guards

The guard no longer depends on the docket version: a shorter live answer gives the live entries plus `MINIMUM`. A docket that reports fewer entries can't open anything `MINIMUM` lists. A malformed answer still falls back, since the key-set, path and pattern checks are unchanged.

## Review notes

**Standards:** no findings. Three lines changed in `read_inventory()`, and the comment was updated as the round asked.

**Spec:** done as decided in round-1.md. I didn't add a red test for topping up `owner_commands`. `facts()['owner_commands']` is read only in `read_pipe()` (`docket-owner.py:453`), and the built-in `build-limit` isn't a `READ_PIPES` verb, so its top-up has no observable effect. The `owner_commands` row in the updated test checks that the answer is accepted and that `--owner` is still refused.

**Risk:** the change only adds to sets the live answer produces, so nothing the live answer protects becomes unprotected. Fallback behaviour (`facts()` when the query fails) is unchanged. I haven't checked the Mac's docket version. It doesn't matter now unless that docket's answer is malformed.
