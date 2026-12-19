---
id: dot-y1m
title: "Stop hook doesn't flag tickets waiting for a build slot"
type: bug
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
close_reason: "Merged in PR 135: stalled-go.py drops tickets docket capacity lists as waiting; stopgap until docket-nwi.13."
stage: "end"
---

## For you
Coordinators stop being blocked at the end of a turn for a ticket that is simply waiting its turn for a build slot. Today they have to hold it with a harness condition and release it by hand later.
## Why now
The skills coordinator reported this on 2026-12-19. `agents/claude-hooks/stalled-go.py` flags a Go ticket whose pickup is `waiting_for_slot` whenever a `[docket] ready: <id>` notice names it. Until docket-nwi.17, docket's old ready pass names tickets that have no slot grant. It happened 5 times in skills today (sk-3du, sk-2vn, sk-a8h, sk-lnd and sk-qpu), and dotfiles saw the same with dot-qlz. Skills' lesson is sk-m9z.
## Touches
`agents/claude-hooks/stalled-go.py`, and its test: treat pickup `waiting_for_slot` as not stalled, whether or not a brief is prepared. First find where the flag comes from. It could be `docket stalled --json`, the ready notice, or `go-state.py`. If the source is docket's or skills' output, not this hook, report it so the coordinator can route it.
## Leaves alone
Every other stalled kind (`unclaimed`, `turn_ended`, `stale_holds`, `unreported`).
## How to check
A test where the queue has a `waiting_for_slot` ticket named by a ready notice: Stop is not blocked. An `unclaimed` ticket still blocks. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small. A ticket whose slot never comes stays visible in `docket capacity` and in `docket ready --go`.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19T13:51:52-05:00 skills coordinator: the flag comes from docket, not stalled-go.py. 'docket stalled --json' marks prepared tickets that are waiting for a slot as kind 'stalled' (unprepared ones as 'waiting_for_slot'). Skills asked the docket coordinator to fix it there. If docket fixes it, close this ticket with no hook change.
- 2026-12-19 user: 2026-12-19T14:04:29-05:00 docket coordinator: stopgap before docket-nwi.13: stalled-go.py treats a ticket listed in 'docket capacity --json' waiting[] (read in that ticket's repo) as accounted for, not stalled. Harmless once nwi.13 lands. Coordinator took it; released the nwi.13 hold.
