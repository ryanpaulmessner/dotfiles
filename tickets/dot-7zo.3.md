---
id: dot-7zo.3
title: "Where does agent context reach the foreman service, and where only the offline ticket CLI?"
type: decision
status: closed
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "AGENTS.md blocks are offline-only; service instructions live in the foreman, dispatch, orient, flow and to-tickets skills, the pi foreman-wait extension and pi-window"
---

## Question

Inventory every foreman touchpoint: BEGIN FOREMAN blocks in AGENTS.md files, ~/dev/AGENTS.md, skills in ~/dev/utils/skills (foreman, dispatch, orient, flow, wayfinder, to-tickets, devserve), pi extensions and settings, codex and antigravity config, aliases, FOREMAN_TOKEN_FILE and other env. For each, say whether it needs the running service (web, worker, tmux -L foreman, Postgres) or works from tickets/ alone.

## Notes
- 2026-12-12 research: report at builds/dot-7zo.3/report.md. All 16 BEGIN FOREMAN blocks only point at the foreman skill. Service instructions: foreman/SKILL.md lines 91-260, plus dispatch, orient, flow, to-tickets, tight-spec, design-pack and one-line ask-decision rules in tdd, diagnosing-bugs, verify-before-claiming, lessons. Automatic callers: pi/foreman-wait (in ~/.pi/agent/settings.json packages) and dispatch/scripts/pi-window. Shell: FOREMAN_TOKEN_FILE export in ~/.zshenv.local, coord function in aliases (restarts the units) and config/airmux/coordinator.yml. Claude, codex, antigravity, opencode config clean. Service verbs exit 0 with a warning when the service is down. System postgresql.service is still running.
