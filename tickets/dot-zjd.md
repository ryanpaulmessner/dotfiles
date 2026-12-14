---
id: dot-zjd
title: "Stop hook: refuse a coordinator Stop while go-state lists stale holds or unreported reports"
type: feature
status: closed
priority: 1
parent: null
blocked_by: []
related: ["dot-8d6"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 77 (owner approved, dot-q-d9e181383fafb591). Hook suite and task ci:run pass on a fresh checkout of master; live from the main checkout with no registration change. Not verified: a block inside a real Claude Code turn and live global routing."
---

## Why
Owner correction on 2026-12-14 (to the docket coordinator): agents only stop when there is no work left or we park them. The dispatch wake-up read go-state.py (skills, installed) now prints stale_holds (holds over an hour old that wait on neither the owner nor an open ticket) and unreported (a report file whose message never arrived). Nothing enforces acting on them: coordinators ended turns saying they were waiting. In dotfiles the same day, four holds sat for 16 hours with no open owner step behind them, and a finished build report went unread for 90 minutes. Requested by the skills coordinator; the skills half is sk-4gn.

## What to build
Extend agents/claude-hooks/stalled-go.py (dot-8d6): in a coordinator session it also runs the installed go-state.py in the repo and blocks the Stop once when stale_holds or unreported is non-empty, the same way it treats stalled Go tickets. The refusal names each entry and the accepted moves: do it yourself, check the fact directly, or file an owner step and re-hold with the waits-on owner option.

## Acceptance
- [ ] A stale hold or an unreported report blocks a coordinator Stop once per turn, with each entry named and the accepted moves listed
- [ ] Silent, with one line on stderr, when go-state.py is missing, fails, times out or prints something unreadable; note that it exits 4 on an empty board with valid output
- [ ] Same coordinator scope as dot-8d6 (Claude Code only; builds, worktrees and subagents excluded); the global coordinator's behaviour is decided before building
- [ ] Hook tests cover stale hold, unreported, clean and failure fixtures; task ci:run passes

## Ask first
Where the hook finds go-state.py without putting a machine path in a tracked file, and whether the global coordinator blocks or only reports for its fallback repos.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: From the skills coordinator (2026-12-14): run "$HOME/.claude/skills/dispatch/scripts/go-state.py" with the main checkout as cwd; a missing file means no check, allow the stop. Exits 0, 3 and 4 print valid JSON with keys go_outside_queue, board, unreported, stale_holds (0 work on the board, 3 hidden go marks, 4 empty board); exit 1 is a failed read with empty stdout, do not block. Entries: unreported [{id, report}], stale_holds [{id, reason, age_minutes}]. This settles the first Ask first item; the global coordinator question remains.
- 2026-12-14 user: Coordinator decision for the open Ask first item: the global coordinator follows the rule dot-8d6 set (checks only fallback repos routed to it; told to notify the owner once and leave actions to the repo coordinator).
