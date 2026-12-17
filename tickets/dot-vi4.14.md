---
id: dot-vi4.14
title: "Can a standalone Rust window (GPUI) replace the Herdr mod as docket's view?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: []
related: ["dot-vi4.8"]
supersedes: []
discovered_from: null
labels: ["wayfinder:prototype"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "native GPUI window chosen for docket's views; Herdr mod is interim only"
---

## Question

Ryan chose a native Rust window for docket's views (2026-12-12), with Herdr left to manage terminals and build sessions. Probe: a standalone GPUI window, built as part of docket, that draws the graph screen from real tickets with pan and zoom. If it fails, the fallback is to keep the Herdr mod as the view. No database and no separate service: the window watches files while open.

## Notes
- 2026-12-13 user: 2026-12-12 probe built in ~/dev/utils/docket on branch probe/gpui-window (probe-gpui/, about 140 lines of Rust on gpui 0.3.0 and gpui_platform 0.3.0 with the wayland feature; Rust 1.100.1 via mise). It compiles, opens a native Wayland window and stays up at about 250 MB and 3.5% CPU idle in a debug build. Not yet seen by anyone: the agent has no safe way to screenshot a native window (a screen-region capture caught other windows and was deleted). Waiting on Ryan to look at it: pan, zoom, click highlight, text quality.
- 2026-12-13 user: 2026-12-12 Ryan looked at the probe: the window looks good and matches the Herdr view. Decision: docket's views are a native Rust window on GPUI, part of docket (docket ui); no database, no separate service. The Herdr mod stays as the interim view until the window replaces it.
