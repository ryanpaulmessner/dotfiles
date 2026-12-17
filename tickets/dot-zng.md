---
id: dot-zng
title: "Hold each coordinator at turn end only for its own initiative"
type: feature
status: closed
priority: 2
parent: null
blocked_by: ["dot-98a"]
related: ["dot-98a"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "Merged in PR 101 (a387b1d). Coordinators are held at turn end only for their own initiative; repo coordinator gets the rest and a gone initiative's work. Live check in this checkout unchanged with no initiative coordinators."
---

## For you
Each initiative's coordinator is held at the end of its turn only for its own initiative's stalled work, reports and holds, and the repo coordinator only for the rest, so no coordinator is told to clear another initiative's queue.

## Why now
Part of the one-coordinator-per-initiative spec you approved (docket `docs/specs/epic-coordinators.md`, decision 12 and the builder check "Partition work, not capacity"). The two turn-end hooks, `stalled-go.py` and `recorded-asks.py`, live in this repo, so their scope rule is ours. Requested by the docket and skills coordinators on 2026-12-17.

Do not start before docket-8i6.1 (docket: `docket stalled --scope` and `ready --go --scope`) and skills sk-e21 (scoped `go-state.py` and the launcher's scope label) are merged and installed. Docket cannot record blockers across repos; the dotfiles coordinator holds this ticket until both have landed.

## Touches
`agents/claude-hooks/stalled-go.py`, `recorded-asks.py`, `coordinator.py` and their tests:

1. Read the session's scope from its live Herdr labels (`scope=<epic id>`; none means the repo coordinator), using the identity from the merge-guard ticket.
2. `stalled-go.py` asks docket and `go-state.py` for that scope only (`--scope <epic>`, or `--scope repo` for the repo coordinator) and blocks only on findings in it. The stalled-work fingerprint is kept per scope.
3. `recorded-asks.py` keeps its rule for every coordinator; the open-question lookup stays per checkout unless docket offers a scoped list.
4. The global coordinator and sessions outside Herdr behave as today.

## Leaves alone
The merge guard (separate ticket). Notice routing, the merge queue and the launcher. The chat-session rules from dot-wpb.

## How to check
Hook tests with a stand-in Herdr and stand-in docket: with stalled work under epic A and under epic B, A's coordinator is blocked only for A's ticket, B's only for B's, and the repo coordinator for neither (both are covered); with A's coordinator gone, the repo coordinator is blocked for A's ticket. Then live once both initiatives run.

## Risk or cost
Medium. A scope mistake silences a reminder that should fire; the rule fails toward the repo coordinator (unscoped or unknown scope means repo scope), so work is never left with nobody held for it.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
- 2026-12-16 user: Build question answered: coordinators keep blocking on every Stop with findings (no dedup); only the global coordinator uses fingerprints and it is unchanged. The brief's fingerprint seam was a coordinator error and is dropped.
