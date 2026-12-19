---
id: dot-slp
title: "Add docket's capacity commands to the guard's built-in list"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: ["dot-9iw"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 125: MINIMUM owner_commands includes capacity set and capacity order. owner_commands doesn't refuse owner commands piped into scripts; that would be a new rule."
stage: "end"
---

## For you
The guard's built-in list matches docket's owner commands again, now including the new build-slot settings commands.
## Why now
docket-nwi.10 (build-slot settings) adds two owner-gated commands, `capacity set` and `capacity order`. The docket coordinator routed this on 2026-12-19. Docket's live `guard paths` answer lists them once installed; MINIMUM is only the fallback and the top-up for an older docket's answer. Follows dot-9iw, which added `work-branch` the same way.
## Touches
`agents/claude-hooks/docket-owner.py` MINIMUM `owner_commands`: `{'build-limit', 'work-branch'}` becomes `{'build-limit', 'capacity order', 'capacity set', 'work-branch'}`. Add a test like dot-9iw's.
As dot-9iw found, the guard uses `owner_commands` only to stop such a command passing as a read piped into a script. Neither command is an allowed read, so the test should check exactly that: `docket capacity set 3 | python3 -c ...` is refused from an answer that omits them.
## Leaves alone
The rest of the guard, and docket.
## How to check
The new test passes and the existing guard tests stay green. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small, and only tightens. **Same file as dot-zxb** (building now): start after dot-zxb merges.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19 coordinator: build found owner_commands never refuses a piped capacity set/order (read_pipe only exempts READ_PIPES matches). Chose option A: keep the MINIMUM sync, test it at facts level. A separate rule refusing owner commands piped into scripts would be new scope.
