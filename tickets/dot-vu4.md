---
id: dot-vu4
title: "Guard fallback protects the newer docket records too"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-b7j"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 106 (dfce131) at the owner-approved head 8d9e8be after both gates (197 hook tests, task ci:run) and GitHub checks passed. Live guard resolves to the merged docket-owner.py and accepts the installed docket answer (docket ready passes through it). Fallback now protects all eight newer records; a shorter answer from an older docket is topped up, not rejected."
---

## For you
If the docket command is ever missing or broken, agents still can't write to any of your approval records, including the new signed approvals. Today that fallback protects only the records that existed on 15 December.
## Why now
Docket's signed far approval (docket-vbl, docket PR 352) merged on 2026-12-17 and added new owner records. The docket build recommended this follow-up, relayed by the skills coordinator. Comparing the guard's built-in list with `docket guard paths --json` (docket 0.1.0, 2026-12-18) shows eight protected entries the fallback lacks.
## Touches
`agents/claude-hooks/docket-owner.py` MINIMUM: add `signed-approval`, `pulls`, `remote`, `requests.json` and `sent-back` to `data`, and `docket/kept`, `docket/questions` and `docket/steps` to `git_common`. `owner_commands` stays as is: with docket unavailable every docket command is already refused, so adding `pull unpair` there would change nothing. `agents/claude-hooks/test_docket_owner.py`: a fallback case for each added entry. `agents/claude-hooks/test_merge_approval.py`: a case where `docket pull show` reports a v2 (signed) receipt in the same six-key verdict, proving the merge guard accepts it unchanged.
## Leaves alone
Behaviour while docket answers (the live list wins), the fallback rule you chose in dot-q-dc299288709bc930 (protect the built-in list, let other edits through, refuse docket commands and merges), docket itself, and live Claude settings.
## How to check
With docket hidden from PATH, an agent write into `~/.local/share/docket/signed-approval/` or `.git/docket/steps/` is refused, and an edit to README.md still passes. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small: about 10 lines plus tests. The fallback protects more paths; it never loosens anything.
## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
