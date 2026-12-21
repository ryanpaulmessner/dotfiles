---
id: dot-7zo.17
title: "Bring the remaining foreman projects onto docket"
type: epic
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-7zo"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-21
close_reason: "Owner accepted dot-q-348fbfb6a79bb08a on 2026-12-21: the wow-addons workspace is in the docket window (repo status Added, docket check valid), ui-o-matic never moves and foreman stays as an archive. README unchanged: it does not mention foreman or the wow-addons workspace, so nothing changed for a reader."
---

## For you
The repos that still keep their tickets the old foreman way (the WoW addon repos and foreman itself) show up in the docket window like dotfiles does, one repo at a time, in an order you pick.
## Why now
You asked for it on 2026-12-13, once docket's navigation work was done, so the window can hold more than a handful of repos.
## Touches
One repo per ticket: its ticket settings and id prefix, its commit hook, the ticket section of its AGENTS.md, the docket window's list of repos. Before any move, a triage of that repo's open tickets.
## Leaves alone
The ticket contents and history, the addons and apps themselves, foreman's code (it stays parked, not uninstalled), repos with no tickets folder.
## How to check
Open the docket window, pick the moved repo and see its tickets on the Board; run `docket check` in that repo and get a valid result.
## Risk or cost
Large backlogs (ui-o-matic has about 214 open tickets) can swamp the Board unless triaged first. Open questions you still decide: the order, which repos get their own coordinator, and whether foreman's backlog moves or is archived.
## Visual change
No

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

## Notes
- 2026-12-17 user: Owner, 2026-12-17 (dot-q-0b3ec57acb0c2252): "no ui-o-matic ever". ui-o-matic is out of scope permanently; it keeps its foreman tickets. we_go_next_dev and gw2 already moved to docket outside this epic. Remaining candidates: the wow-addons workspace (4 open) and foreman (74 open); confirmation of their handling asked separately.
