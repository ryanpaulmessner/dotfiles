---
id: dot-vi4.8
title: "Which surfaces host the views?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: ["dot-vi4.2","dot-vi4.6"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "a Herdr app mod hosts dashboard, graph and task page; build state read live from Herdr; Omarchy app only as fallback"
---

## Question

Herdr mod, Omarchy plugin, Omarchy app, terminal view, or a combination, and what each one is for.

## Notes
- 2026-12-13 user: 2026-12-12 user: accepted the recommendation. All views live in a Herdr app mod: a dashboard of what is building, the dependency graph with live node states, and a task page with metadata and documents. Live build state is derived from Herdr terminals labelled with a ticket id; no daemon and no second store. An Omarchy app is the fallback only if a short drawing prototype shows the mod cannot draw the graph well.
- 2026-12-13 user: 2026-12-12 reopened in part by Ryan: views move from a Herdr mod to a native Rust window that is part of docket (docket ui), pending the probe in dot-vi4.14. The Herdr mod stays as the interim view.
