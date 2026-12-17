---
id: dot-vi4.6
title: "What did beads and the foreman board get wrong, and what must this tracker do every day?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "must be light (no database or daemon load); jobs are a dependency view, a what-is-building dashboard, a DAG with live node states, per-task drill-down, and a fixed document structure tied to tasks for fast decisions"
---

## Question

Pin the jobs this tool does for the user and for agents, what made beads unpleasant, what was good and bad about the foreman board, and what 'visually work through tasks' means in practice.

## Notes
- 2026-12-13 user: 2026-12-12 user: beads was extremely resource intensive with its Dolt database; with gastown it bogged the whole system down. Wants: a view of task dependencies; a dashboard of what is building; a visual DAG whose nodes show different states as the overall build progresses; drill into any task to see the metadata tracked for it. Wants agents' stray documentation constrained and funnelled into a strictly prescribed directory structure, because agents invent a new convention each time; then to view each task with its related documents, so that when a decision is needed everything relevant is quick to reach.
