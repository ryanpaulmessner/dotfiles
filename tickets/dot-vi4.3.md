---
id: dot-vi4.3
title: "What do good dependency-graph and progress views look like in existing tools?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "no existing tool gives a walkable dependency graph; prototype a frontier outline, a focus walk and a wave board"
---

## Question

Survey prior art for local and agent-oriented trackers and for dependency graph views: layered DAG layout, critical path, ready frontier, burn-up and progress views, keyboard-driven walkthroughs. Include the Herdr community boards (herdr-beads, herdboard, herdr-linear-board), beads viewers, Linear, taskwarrior, git-bug and any terminal or native graph views. Say what each does well and badly.

## Notes
- 2026-12-13 user: 2026-12-12 research: report at builds/dot-vi4.3/report.md. No screenshots were viewed and no tool was run. All six Herdr community boards are status kanbans; none draws a dependency graph. Readable tools never show the whole graph: they show a neighbourhood, a de-duplicated tree, or dependency layers as lists. Reusable progress ideas: burn-up with a scope line, done/total counts on parents, and 'closing this unblocks N' ranking. Complaints about beads concern its daemon, sync, Dolt and invasiveness, not its graph model. Three concepts to prototype: a frontier outline, a focus walk centred on one ticket, and a wave board with dependency layers as columns plus a progress strip. Ten principles and a pitfalls list are in the report. beads_viewer's licence excludes Anthropic and OpenAI and anyone acting for them: agents must not run it or copy its code. Correction by the coordinating session: the report's 'a Herdr view is terminal-only' applies to the old herdr multiplexer's plugins; Herdr app mods draw native elements (see builds/dot-vi4.2/report.md), so its rows-before-boxes principle is a preference there, not a constraint.
