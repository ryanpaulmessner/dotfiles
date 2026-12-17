---
id: dot-z82
title: "Don't report a build you stopped as stalled at turn end"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Not needed: docket-b34 adds a hold target --waits-on instruction:<id> with no time limit, so docket stalled stops flagging stopped builds itself, and skills sk-o52 switches the stop to it. stalled-go.py then needs no change."
---

## For you
When you stop a build and its ticket is held "Stopped on the owner's instruction", the coordinator will stop being told at turn end, an hour later, that the ticket is stalled. The stopped ticket stays parked until you say otherwise.

## Why now
Requested by the skills coordinator on 2026-12-17 for skills ticket sk-y87 (publishing), which holds a stopped build's ticket with a re-scope hold whose reason starts "Stopped on the owner's instruction <id>". After one hour docket's `stalled --json` marks an aged re-scope hold `stalled` (docket-core `RESCOPE_GRACE`), and `agents/claude-hooks/stalled-go.py` lists every `stalled` row under "Stalled Go tickets", so the coordinator is pushed to relaunch work you stopped. The skills side says go-state.py accounts for such holds; the installed go-state.py does not yet show that rule, so this waits until skills names the field it exposes.

## Touches
`agents/claude-hooks/stalled-go.py` and its tests: drop a docket `stalled` row when go-state.py accounts for that ticket (one source of truth, read from go-state's output rather than matching reason text in this repo). AGENTS.md "Claude Stop hook" if the listed reasons change.

## Leaves alone
docket's stalled rules, go-state.py itself, the stale-hold and unreported sections, scope handling from dot-zng, the global coordinator's fingerprint.

## How to check
Hook tests with stand-in docket and go-state: an aged re-scope hold that go-state accounts for is not listed; an aged re-scope hold it does not account for is still listed; other stalled rows unchanged. Live: with sk-y87's stopped ticket held over an hour, the skills coordinator's turn end does not list it.

## Risk or cost
Low. A wrong match would hide a real stalled ticket; tests cover both sides.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Deferred by request
