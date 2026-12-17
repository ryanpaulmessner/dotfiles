---
id: dot-aez
title: "Apply the coordinator-only guard to build launch and restart"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in pull request 3 with all 11 checks passing. launch.py go and restart now get the same role refusal as start and round."
---

## For you
Keep build launches and restarts with the coordinator when the owner chat uses the current dispatch commands.
## Why now
A disposable role fixture passed inert command text to the shell hook. The owner-chat identity was refused for start and round but allowed for go and restart. Both newer commands can initiate builds.
## Touches
Extend the launch.py verb checks in agents/claude-hooks/role_commands.py and the existing role tests in test_roles.py. Cover the ordinary and command-scoped harness forms of go and restart.
## Leaves alone
Coordinator launches, help, quoted ticket prose, Docket approval state, the launcher implementation and live settings.
## How to check
Use disposable identity fixtures and inert hook input only. Confirm owner-chat, conflicting and unknown identities get the same refusal as start. Confirm coordinators, help and quoted messages still pass. Run task ci:hooks and task ci:run.
## Risk or cost
An overly broad match could block ordinary coordinator work. An incomplete match leaves a gap in the existing separation of duties.
## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
