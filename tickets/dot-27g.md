---
id: dot-27g
title: "Merge guard follows docket's merge spec"
type: epic
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Both children merged (PRs 141, 142). README unchanged: it doesn't describe the merge guard, so nothing changed for a reader."
---

## For you
The merge guard (agents/claude-hooks/merge-approval.py) understands every answer docket's merge specs define: typed merge verdicts, carried approvals, blocked pulls, and refuses squash and rebase.

## Why now
Docket's merge-types (skills sk-zss) and merge-strategy specs added new answers to docket pull show during 2026-12-19. dot-qot and dot-i65 already handled two of them.

## Touches
merge-approval.py and its tests; AGENTS.md merge paragraphs.

## Leaves alone
Other guards.

## How to check
Each child's tests; the guard's answer for each docket reason is either a pinned allow or a refusal that names what to do.

## Risk or cost
High: every child changes a merge guard and needs the owner's Approve.

## Visual change
No

## Notes
Children: dot-hfs (typed verdicts) and docket's blocked answer.
- 2026-12-19 docket: Backlog: Created without an approved epic
