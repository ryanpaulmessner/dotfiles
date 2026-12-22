# dot-qot report: merge guard refuses squash and rebase

Status: complete. Commit `ce2fe52` on `fix/dot-qot-no-squash` (base `c2d4a0a`).

## What changed
- `agents/claude-hooks/merge-approval.py`: the flag loop refuses `--squash`, `--rebase`, `-s`, `-r`, combined short flags containing s or r (`-sd`, `-dr`, `-ms`), and `=true`/`=false` spellings. The refusal names the flag and says "Use --merge". It runs in the flag loop, before any checkout or approval lookup. The plain-merge regex now accepts only `-[dm]+`, `--merge`, `--admin`, `--delete-branch`, `--disable-auto`, all with the same `=true`/`=false` allowance as before.
- `agents/claude-hooks/test_merge_approval.py`: two tests.
  - `test_squash_and_rebase_refused_before_lookup` (seam 1). No approval is on file, and it asserts no lookup happened. It failed before the change (11 subtests) and passes now.
  - `test_plain_merge_flags_allowed` (seam 2). Passes before and after.
- `AGENTS.md`: the merge paragraph says the guard refuses squash and rebase and to merge with `--merge`.

## Evidence
- `python3 -m unittest test_merge_approval`: 34 tests OK.
- The first `ci:hooks` run failed on 33 squash/rebase lines in `~/dev/utils/skills/pi/house-guard/test.ts`. Coordinator filed sk-vaj (skills PR #237) and it merged. `ci:hooks` then passed: 241 skills house-guard tests OK.

## Gates (at HEAD `ce2fe52`)
1. `nice -n 19 task --concurrency 4 ci:hooks` → OK
2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `closeout.py gate dot-qot` recorded both commands: `gates fix/dot-qot-no-squash: ok`.
- `git status --short` is clean.

## Review notes
- **Standards:** matches the `--auto` refusal pattern in the same loop. No new helpers.
- **Spec:** every refusal case in the brief is covered by the new test. Pin rules, accepted reasons and other guards are unchanged.
- **Risk:** the change only narrows what is accepted. It touches no persistence, wire format, public API or concurrency. The regex `-[dmrs]*[sr][dmrs]*` is only reached for words that did not match earlier branches (`-R`, `-A`, `-b`, `-F`, `-t`, `--match-head-commit`, `--auto`), so values consumed by those branches are not misread as flags.
- **Open:** none.

## Deviations
- The brief asked for granular commits. The hook change and the AGENTS.md line landed as one commit (`ce2fe52`), because the first commit attempt was refused by the `ci:run` commit hook and I staged both before retrying.

## Try it
Not applicable: no user-facing behavior changes. No preview, walkthrough or recording.
