---
id: dot-7zo.17
title: "Bring the remaining foreman projects onto docket"
type: epic
status: open
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: null
close_reason: null
---

## Why
Owner, 2026-12-13: "once the navigation/menu stuff is done, let's start integrating other projects that were in foreman".

## Waits for
docket's navigation epic (docket-dnc.37): the project picker and All projects queues, so the window holds more than a handful of repos. Not expressible as a dependency across repos: check that epic before starting.

## Candidates (main checkouts that still keep foreman tickets, counted 2026-12-13)
- games/wow-addons/ui-o-matic: 419 tickets, 214 open
- games/wow-addons/we_go_next_dev: 118 tickets, 24 open
- games/wow-addons (workspace): 12 tickets, 4 open
- utils/foreman: 216 tickets, 74 open (the parked tool itself: decide whether it moves or is archived)
Already on docket: dotfiles, skills, docket, form-engine.

## Shape
One ticket per repo, in an order the owner picks. Per repo: docket.toml and prefix, commit hook, AGENTS.md ticket section, convert or keep ticket files as docket reads them, add to the window's config, decide whether it gets its own coordinator. Before any of it, a triage of each repo's open tickets (ui-o-matic's 214 will swamp the Board otherwise).

## Not decided
Order; which repos get a coordinator; what happens to foreman's own backlog; whether repos with no tickets folder (music apps, gw2) join.
