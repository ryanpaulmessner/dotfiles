---
id: dot-hfs
title: "Merge guard accepts typed merge verdicts"
type: task
status: closed
priority: 1
parent: null
blocked_by: ["docket-bzn"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR 145; merge guard accepts type_personal and type_prototyping"
stage: "end"
---

## For you
The merge guards accept docket's two new merge answers (type_personal, type_prototyping), so personal and prototyping projects can merge without your Approve. Everything else they refuse stays refused.

## Why now
Merge-types spec (skills sk-zss; docs/specs/merge-types.md decision 8). Today the Claude Code merge hook refuses any reason other than owner_approved or records_only. Blocked by docket's typed verdict ticket (cross-repo, noted).

## Touches
agents/claude-hooks/merge-approval.py and its tests; pi house-guard and the agy hook in skills if they check merges (check first; route any skills change to the skills coordinator).

## Leaves alone
Head pinning, --auto refusal, shell-string checks, every other guard.

## How to check
Hook tests: type_personal and type_prototyping with approved true and a matching pin are allowed; the same reasons with approved false, a wrong pin or an unknown reason are refused; owner_approved and records_only behave as before. This file is a protected path, so its own pull request needs your Approve whatever dotfiles' type.

## Risk or cost
High: a merge guard; keep the change to the reason list.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Blocked by docket docket-bzn (cross-repo). Epic: skills sk-zss.
- 2026-12-19 user: 2026-12-19T16:03:56-05:00 docket-chat relayed owner choice A (factory work first): dot-hfs is P1; start it ahead of other Go work once docket-bzn merges.
