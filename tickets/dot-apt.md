---
id: dot-apt
title: "Shell guard tells a coordinator it is owner chat when the Herdr lookup times out"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-22
close_reason: "Merged in PR 152 (merge d80263d). role_commands.py now refuses an unknown Herdr identity with \"Herdr identity unknown: lookup timed out or failed; retry the command.\"; owner chat keeps coordinator-only. Role tests and ci:hooks passed at c47cc45. No claude-hooks.json change, so no restart."
stage: "end"
---

## For you

When Herdr is briefly slow to answer, a coordinator's ticket commands are refused with "coordinator-only: write an instruction note on the ticket instead", which is the message meant for owner chat. This happened to the docket coordinator: even a read like listing holds was refused. After the fix, a coordinator whose identity can't be read in time gets a message saying the Herdr lookup timed out and to retry, and a slow Herdr no longer makes the guard misread who is asking.

Incident 2026-12-21, about 19:50 to 19:54, reported by the docket coordinator (t5cg): `role_commands.py` refused its hold and hold-list commands, then allowed them a minute later with nothing changed. `coordinator.identity()` returned `Identity('unknown')` for a live `role=coordinator` terminal that was the only coordinator in its checkout. Likely cause: `probe('hc', 'ls', '--label', 'role=coordinator', '--json', timeout=2)` (and the `hc get` probe, also 2 seconds, in `coordinator.py`) ran past 2 seconds while hc waited on the unreachable my_mac machine. `hc machine ls` shows my_mac unreachable (ssh connect timeout); the same listing took 0.008 s when checked afterwards, so the stall comes and goes.

Two parts, in `agents/claude-hooks/role_commands.py` and `coordinator.py`:
1. Refusal text: `role_commands.py` treats `unknown` the same as `owner-chat` (line 135) and gives the owner-chat refusal (line 141). For `unknown`, say something like "Herdr identity unknown (the hc lookup timed out or failed); retry". Keep it refusing (fail closed). Only the message changes. `conflict` keeps its own wording.
2. Cause: find out whether the 2-second probes stall because hc waits on unreachable machines for a label listing. If hc can scope the listing to this machine, or answer from local state, use that. Otherwise, raise the timeout within the guard's 15-second budget. Probe this against an unreachable machine before choosing; don't guess.

## How to check

In `test_roles.py`, with a stubbed probe that times out for a live coordinator, a coordinator ticket command is refused with the "identity unknown; retry" message, not "coordinator-only". Owner chat still gets "coordinator-only". With a working probe, the coordinator's hold commands pass. If part 2 changes the listing call, show the coordinator identity resolving while a configured machine is unreachable.

## Visual change

No

## Notes
- 2026-12-21 docket: Backlog: Created without an approved epic
