---
id: dot-i65
title: "Merge guard accepts docket's approval_carried verdict"
type: task
status: closed
priority: 2
parent: null
blocked_by: ["docket-p9m.8"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 140: merge-approval.py accepts approval_carried (approved true, 40-hex approved_head, head equal to the pin); every other answer judged as before."
stage: "end"
---

## For you
When docket carries your Approve forward to a new head (reason approval_carried, approved true, with an approved_head field), the merge guard accepts it under the same head pin, so you aren't asked to approve again for a change docket already counts as covered. Any other reason it refuses today stays refused.

## Why now
Docket's owner-approved merge-strategy spec (docket docs/specs/merge-strategy.md, decision 22 and the approval_carried reason; breakdown approved in docket-q-d8480292c2152481). Requested by the docket coordinator. Blocked by docket-p9m.8, which defines the reason.

## Touches
agents/claude-hooks/merge-approval.py and its tests. Check skills' pi house-guard and agy hook; route any skills change to the skills coordinator.

## Leaves alone
Head pinning, --auto refusal, shell-string checks, the squash and rebase refusal, every other guard.

## How to check
Hook tests: approval_carried with approved true and head matching the --match-head-commit pin is allowed; approved false, a head mismatch, or a missing or malformed approved_head is refused; owner_approved and records_only behave as before. Match docket-p9m.8's final field definitions. This guard is a protected path, so its own pull request needs your Approve.

## Risk or cost
High: a merge guard; keep the change to the accepted reason.

## Visual change
No

## Notes
Same file as dot-hfs and the squash/rebase ticket.
- 2026-12-19 docket: Backlog: Created without an approved epic
