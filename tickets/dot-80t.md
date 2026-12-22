---
id: dot-80t
title: "Agent asked the owner to request a feature from Herdr upstream -> hook refuses that question"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR 149: the shell guard refuses docket questions asking the owner to request Herdr features upstream"
stage: "end"
---

## For you

An agent can no longer file a docket question asking you to approve opening an issue or feature request on Herdr's public project. The guard refuses it and tells the agent to solve the gap in docket or the skills, or to record it on the ticket.

Incident 2026-12-20: the docket coordinator filed docket-q-391a29347351bc16. It was a confirm asking the owner to approve opening an issue on Herdr's public project for an hc option that never starts a server, because docket couldn't fully close a gap itself. Owner: "stop asking me to beg herdr for shit when you can't do something, it's not helpful". It looked right because posting on a public project is outward-facing, so asking seemed the careful move. What he wants is the gap solved or accepted on our side.

The lessons skill names `~/.claude/hooks/block-workflow-mistakes.sh` and `test-hooks.sh`, which don't exist in this repo. As in dot-frv, put the check in the existing shell guard (`agents/claude-hooks/block-dangerous-shell.sh` or a helper it calls, which pi gets through house-guard) and the cases in `agents/claude-hooks/test_dangerous_shell.py`, unless the build finds a reason for a new registered script. Size the rule to this incident: a `docket question new` whose title or ask proposes opening an issue or request on Herdr's project.

## How to check

check: hook, ~/.claude/hooks/block-workflow-mistakes.sh (pi through house-guard); in this repo, the existing shell guard and test_dangerous_shell.py as above
blocks: docket question new --ticket docket-c9s --kind confirm with title 'Open an issue on Herdr's public project asking for an hc option that never starts a server' (a docket question new whose title or ask proposes opening an issue or request on Herdr's project); refusal says: solve it in docket or the skills, or record the gap on the ticket; do not ask the owner to request it upstream
passes: docket question new --kind design 'Offline machine tab: where should the offline icon go?'
build state: filed

Add both cases to the guard's tests when built.

## Visual change

No

## Notes
- 2026-12-20 docket: Backlog: Created without an approved epic
