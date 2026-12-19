---
id: dot-j59
title: "Guard docket's jev record in the built-in list"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 136: MINIMUM git_common includes docket/jev. The owner_commands gap is filed as dot-jk5."
stage: "end"
---

## For you
The guard's built-in list of Git-side docket records matches docket's again: it includes `docket/jev`, so writes to it stay refused when docket's `guard paths` answer is missing or older.
## Why now
The dot-1kz build found on 2026-12-19 that docket's live `guard paths --json` lists `docket/jev` under `git_common`, and that MINIMUM in `agents/claude-hooks/docket-owner.py` lacks it. The coordinator confirmed that the live answer minus MINIMUM is exactly `docket/jev` once dot-1kz merged.
## Touches
MINIMUM `git_common` in `agents/claude-hooks/docket-owner.py` gains `'docket/jev'`. Add a test like dot-1kz's `test_review_record_is_built_in`. Also check whether docket added any owner command for jev that MINIMUM `owner_commands` lacks.
## Leaves alone
The rest of the guard, and docket.
## How to check
Writes under `.git/docket/jev` are refused from an answer that omits it, on fallback, and from a linked worktree. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small; it only tightens. Same file as dot-djo (building), so start after it merges.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
