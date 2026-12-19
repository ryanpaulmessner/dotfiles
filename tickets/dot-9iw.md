---
id: dot-9iw
title: "Add docket's work-branch record and command to the guard's built-in list"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-xpw"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 114 at the owner-approved head ec875df; checks and ci:hooks/ci:run passed. MINIMUM now includes docket/work-branch (git_common) and work-branch (owner_commands); test_work_branch_is_built_in failed 3 checks before and all 42 guard tests pass after. Live via the linked hook file."
stage: "end"
---

## For you
If the guard can't read docket's list of protected records, it still protects docket's new work-branch record and command, just as it protects the others.
## Why now
docket-a03 (publishing 2026-12-19) adds an owner-only record `docket/work-branch` (listed under `git_common` in `docket guard paths --json`) and an owner command `work-branch` (under `owner_commands`). Routed by the docket coordinator. The live answer is already topped up with MINIMUM and the key set is unchanged, so nothing breaks at install. Only the built-in fallback list lacks the two entries.
## Touches
`agents/claude-hooks/docket-owner.py` MINIMUM: add `docket/work-branch` to `git_common` and `work-branch` to `owner_commands`. Tests in `agents/claude-hooks/test_docket_owner.py`: with docket failing, a write to `<git common>/docket/work-branch` is refused, and an answer missing the two entries still protects them.
## Leaves alone
The rest of the guard, the docket repo, and skills house-guard.
## How to check
`task ci:hooks` and `task ci:run` pass, and the new tests fail before the change.
## Risk or cost
Small, and it only tightens. On fallback every docket command is already refused, so the `owner_commands` entry matters only when an older docket's live answer omits it. dot-vu4 left `owner_commands` unchanged for that reason; adding it is harmless.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
