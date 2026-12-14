---
id: dot-sck
title: "Shell guard: let a coordinator run docket's park command for tickets without Go"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Not a defect: the guard does allow docket's park command (ran it in the main checkout on 2026-12-15). The refusal on 2026-12-14 came from the same shell call also running an inline Python script that read ticket files, which the guard treats as an unclear target. Coordinator misdiagnosis; no code change."
---

## Why
On 2026-12-14 docket check began warning that epics dot-7zo and dot-ttt have no Go and suggesting docket's park-unmarked command. The docket coordinator confirmed a coordinator may run it once per repo in the main checkout (it moves every open ticket without Go to Backlog with a dated note). The live shell guard refused it as an owner action or unclear target, so docket-owner.py does not know the verb.

## Acceptance
- [ ] docket-owner.py allows the park-unmarked verb in a configured main checkout and still refuses it elsewhere
- [ ] Hook tests cover allow and refuse; task ci:run passes

## Notes
In dotfiles the command would park dot-7zo, dot-ttt and dot-7zo.17; dot-7zo.13 and dot-ttt.32 keep their own Go.
- 2026-12-14 docket: Backlog: Created without an approved epic
