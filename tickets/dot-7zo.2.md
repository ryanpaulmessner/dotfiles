---
id: dot-7zo.2
title: "What is Herdr's own way to launch, watch and steer parallel agent builds?"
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
close_reason: "hc parent/child runs cover launch, wait, steer and attention; no tickets, approvals or push flow; three probes needed"
---

## Question

Compare hc run/wait/send/templates/events, herdr worktree and the agents list with what the dispatch, orient and foreman skills plus the pi foreman-wait extension do today (pi builds in tmux windows, worktrees, briefs, approvals, close-out). Which house behaviours does Herdr cover natively, which need a thin skill, and which have no equivalent?

## Notes
- 2026-12-12 research: report at builds/dot-7zo.2/report.md. Two products: herdr-app + hc 0.1.23 (running) and the older herdr 0.9.5 multiplexer (idle); herdr worktree/agent belong to the latter. Native method: hc run --bg --name --cwd <agent> "<task>", child reports with hc send <parent>, parent uses hc wait --children, send, read, interrupt, kill, rm. No equivalent for tickets, board stages, decision/review cards, push/PR, close-out, model policy, previews. Recommends thin dispatch/orient skills over hc plus a builder template. dispatch, orient, foreman are house-own; poteto-mode was dropped in favour of flow. Unverified: pi status reporting under hc, pi trust prompt showing as blocked, one launch as both child and new space.
