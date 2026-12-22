---
id: dot-t1g
title: "Coordinator killed a build before its report -> shell guard refuses hc kill on an unreported build"
type: chore
status: in_progress
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-21
closed: null
close_reason: null
stage: "correct"
---

## For you

A coordinator can no longer stop a build terminal with `hc kill` before that build has written its report for the current round. The guard refuses and tells it to wait for the report message, or to record a deliberate stop first.

Incident 2026-12-21, twice, reported by the docket coordinator (t5cg): it ran `hc kill` on design-round build terminals right after publishing their pictures and before they wrote their reports (docket-nwi.34 on t62t, docket-mrx on t686). `retire` then refused for the missing report, and the session could not be resumed while its design question was open, so the coordinator wrote the reports itself. It looked right because the pictures message felt like the end of the round.

The lessons skill names `~/.claude/hooks/block-workflow-mistakes.sh`, which doesn't exist in this repo. As with dot-80t, put the check in the existing shell guard (`agents/claude-hooks/block-dangerous-shell.sh` or a helper it already calls, such as `role_commands.py`, which already reads `hc get` labels for `hc kill`; pi gets it through house-guard), with the cases in `agents/claude-hooks/test_dangerous_shell.py` or `test_roles.py`, unless the build finds a reason for a new registered script. Resolve the ticket's main checkout with `docket doc path report <ticket> --json` from the terminal's cwd rather than guessing a path. Keep it to this incident: a literal `hc kill <address>` on a terminal labelled `ticket=<id>`. `hc rm` and `retire`'s own cleanup stay untouched.

## How to check

check: hook, the existing shell guard as above (pi through house-guard)
blocks: `hc kill t686` when t686 is labelled ticket=docket-mrx and the newest builds/docket-mrx/report*.md in that ticket's main checkout is missing or older than the build's newest brief*.md; refusal says: This build has not reported yet. Wait for its [<ticket> report] message, or stop it deliberately with a reason in loop_record.py event.
passes: `hc kill t686` once builds/docket-mrx/report.md exists and is newer than the brief; `hc kill <address>` for a terminal with no ticket label
build state: filed

The build decides how a deliberate stop passes: for example, a `loop_record.py` event in `loop.md` newer than the newest brief. It adds a test for that case too.

## Visual change

No

## Notes
- 2026-12-21 docket: Backlog: Created without an approved epic
