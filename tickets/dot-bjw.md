---
id: dot-bjw
title: "Stale-hold hook: stop suggesting --waits-on owner for holds Ryan set"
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
closed: 2026-12-18
close_reason: "Merged in PR #11: the stale-hold reminder no longer tells coordinators to file owner steps for holds; which holds count as stale stays in the skills repo."
---

## For you
A ticket you parked ("not now") stays held quietly. You get no "your step" that only carries information.

## How to check
1. Hold a ticket with a reason that quotes Ryan's own answer (a question id or a step id). After 60 minutes the stop hook stalled-go.py does not list it under "Stale holds".
2. The hook text no longer tells the coordinator to "file an owner step and re-hold with --waits-on owner".
3. A hold that waits on a pull request, a question or a build still shows as stale after 60 minutes, as today.

## Visual change
No

## Notes
- 2026-12-17 Ryan answered cms-q-a87479b4c9d76088 (brand-cms): yes, file it. Cause: agents/claude-hooks/stalled-go.py line 152 says "Do it yourself, check the fact directly, or file an owner step and re-hold with --waits-on owner." The brand-cms coordinator followed it for cms-g5d.7; Docket filed an informational step on Ryan's board, and Ryan marked it done with: "why is this a 'your step' ... you shouldn't post 'your steps' that are purely informational, we have other places for those". Coordinators may not edit hooks.
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 user: Coordinator check: the wording is in this repo (agents/claude-hooks/stalled-go.py line 152 and the Stop hook section of AGENTS.md). Which holds count as stale is decided in the skills repo, in dispatch/scripts/go-state.py hold_state: a hold waiting on an answered question or a finished step is listed as stale. Check 1 therefore needs a skills change too; a build here can only fix the wording and must not edit skills files.
