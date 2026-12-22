---
id: dot-4ex
title: "Stalled-go hook counts live slot grants as queued"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR 146; stalled-go counts unexpired grants as queued"
stage: "end"
---

## For you
A coordinator holding a live slot grant for a ticket is no longer told that ticket is stalled, so the stop hook stops suggesting a hold that dispatch's docs now forbid.

## How to check
In `agents/claude-hooks/test_stalled_go.py`, a stalled ticket with an unexpired `capacity.granted` entry (ticket, job, slot, at, expires) is dropped like a `waiting` one; an expired grant still counts as stalled; an unreadable capacity answer still keeps every ticket. `task ci:hooks` passes.

## Visual change
No

## Notes
Requested by skills (2026-12-20), follow-up to sk-yrv, which moves dispatch's go queue onto docket's grants. `not_queued` in `agents/claude-hooks/stalled-go.py` reads only `capacity.waiting`. Count unexpired `granted` entries the same way; compare `expires` (RFC 3339, e.g. `2026-12-20T02:01:34Z`) with the current UTC time, and treat a grant whose expiry can't be parsed as unexpired or expired consistently, saying which in the test. AGENTS.md's stalled-go bullet mentions `waiting`; add granted. Until it lands the coordinator handles false stalls. Standalone: one-off fix, no epic fits (follows dot-y1m).
- 2026-12-20 docket: Backlog: Created without an approved epic
- 2026-12-20 user: Decision: a grant whose expires is missing or unparseable is not accounted for (the ticket stays stalled); a false reminder is cheaper than a hidden stall.
