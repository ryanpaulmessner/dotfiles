---
id: dot-27g.1
title: "Merge guard explains docket's blocked answer"
type: task
status: closed
priority: 2
parent: dot-27g
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged; guard verified by CI"
stage: "end"
---

## For you
When a pull is blocked by an open ticket, the merge refusal says which blockers to close instead of telling the agent to check its docket install.

## Why now
docket-p9m.10 (docket PR 422) added reason "blocked" to docket pull show --json: approved false, approved_at null, and blockers (array of open blocker IDs, local or foreign), present only with that reason. The guard already refuses it, but because of the extra key it says "Unexpected approval response ... Check the installed docket version", which sends agents the wrong way.

## Touches
agents/claude-hooks/merge-approval.py require_approval and its tests.

## Leaves alone
Accepted reasons, head pinning, flag handling.

## How to check
Tests: a blocked answer (approved false, approved_at null, blockers ['a-1','b-2']) is refused with a message naming the blockers; a blocked answer with approved true, a non-null approved_at, or malformed blockers is refused as unexpected; blockers with any other reason is refused as unexpected; other reasons unchanged. An unavailable answer (exit 1) keeps today's 'could not read' refusal.

## Risk or cost
Low: refusal wording only; nothing newly allowed.

## Visual change
No

## Notes
From the docket coordinator, 2026-12-19.
- 2026-12-19 docket: Backlog: Created without an approved epic
