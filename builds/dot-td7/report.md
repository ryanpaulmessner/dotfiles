## Summary

The merge guard accepts docket’s optional `approved_at` field without using it to grant approval. The five existing fields remain mandatory. Only null or a timestamp with an explicit offset is allowed in the new field.

## Evidence

Before the fix, `test_optional_approved_at` failed on all four six-key examples: the hook exited 2 with `Unexpected approval response`. The original five-key record passed.

After the fix, the shell hook returned these results using stand-in docket responses for an approved, pinned pull:

| `approved_at` | Exit | Result |
| --- | --- | --- |
| absent (five keys) | 0 | allowed |
| `2026-12-17T02:23:59.742972041Z` | 0 | allowed |
| `2026-12-17T02:23:59+00:00` | 0 | allowed |
| `null` | 0 | allowed |
| `2026-12-17T02:23:59` | 2 | Unexpected approval response |

`task ci:hooks`: Ran 188 tests in 125.241s, OK. `task ci:run`: All CI checks passed. Main checkout `docket check`: valid, unrelated dot-zng warning.

## Merge Danger

Low. No records are written. A rollback after docket-qd0 ships would block merges on six-key responses. Deploy the guard first.

## Review notes

Reviewed `01a64c22d9fe2aa54b6bb8877403862cbe911c03...3246d62eb49998cdc74d3799488d80eb7d35f180` on `fix/dot-td7-approved-at`.

- Standards: no findings. Only `merge-approval.py` and `test_merge_approval.py` changed. Tests reuse isolated scratch checkouts. `git diff --check` passed.
- Spec: no findings. Version, URL, owner decision, pin and messages are unchanged. Malformed values and other extra keys still fail closed.
- Risk: no findings. Level 4 proof: `test_optional_approved_at`, `test_invalid_approved_at`, `test_invalid_fields` — Ran 3 tests, OK. With and without the field, missing approval and stale pins exited 2 with `No approval on record` and `Wrong head pin` respectively.
- Not verified: real merges with installed docket before and after docket-qd0. These are post-deployment checks for the coordinator, excluded from this build.
- Commit `3246d62eb49998cdc74d3799488d80eb7d35f180`. No tracked changes or new gate artifacts. The pre-existing untracked `.pi/jev-lens.log` remains. No terminals started.
