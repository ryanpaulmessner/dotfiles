## This round
Coordinator review found one Important issue (Risk axis); everything else in your report is accepted.

**Finding (Important): the larger MINIMUM couples guard behaviour to the docket version.** `read_inventory()` raises `QueryFailure` when the live answer lacks any MINIMUM entry. With the new entries, any docket older than PR 352 (merged 2026-12-17) has its whole answer rejected, so every docket command is refused on that machine until docket is upgraded. That breaks a working setup (for example the Mac, whose docket version is unknown) and is the exact failure the owner avoided in dot-q-dc299288709bc930.

**Fix (decided, do not re-ask):** in `read_inventory()`, stop rejecting an answer for missing MINIMUM entries. Keep every other validation (exact key set, config and data_root paths, value patterns, no `.`/`..`). Then set `result[key] = set(values) | minimum`, so the live answer is topped up with the built-in list. A shorter inventory still cannot grant access, because MINIMUM is always protected. Update the comment above MINIMUM to say so.

**Tests (red first):**
- A live answer missing a MINIMUM entry (e.g. the docket 0.1.0 answer minus `signed-approval`, `docket/questions` and `docket/steps`) is accepted: a docket command that the live answer allows is not refused, and a write into `signed-approval` and into `.git/docket/steps` is still refused.
- The existing tests that expect a short answer to fall back need to change to this behaviour. Update them, and name each one in the report.
- Every other existing expectation stays.

Then rerun both gates in order, record them with `closeout.py gate`, commit, and write the report to the new path in `loop.md`.
