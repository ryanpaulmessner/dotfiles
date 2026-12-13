---
id: dot-vi4.2
title: "What can a Herdr app mod, an Omarchy shell plugin and an Omarchy app each draw and do?"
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
close_reason: "Herdr mod suits progress and the ready list; graph in a mod needs a drawing prototype, with an Omarchy app as fallback"
---

## Question

For each surface: can it draw a node-and-edge graph (canvas, paths, SVG, custom layout), animate, scroll and zoom, take keyboard input, run a program and read its JSON, watch files, and open or focus a Herdr terminal? Note size limits, where it lives on screen, and how it is installed and themed.

## Notes
- 2026-12-13 user: 2026-12-12 research: report at builds/dot-vi4.2/report.md. Nothing was run; claims come from type files, docs and shipped source. Herdr mod: best integrated (live spaces and agents, starts an agent on a ticket with one command, hot reload; block, float, pane, tab or overlay). Stroked lines and beziers are declared in gpui-kit.d.ts but no shipped mod uses them; no scale or rotate, so zoom is recomputed; edges cannot animate natively. Omarchy shell plugin: full Qt Quick drawing with an installed node-and-connector precedent, native theme, but only transient surfaces and it shares the desktop shell process. Omarchy app: most capable drawing in a normal window, highest cost, outside Herdr. Recommends Herdr mod for progress and the ready list, and for the graph if a short prototype proves stroked edges with pan and zoom; fallback is an Omarchy app. Herdr is not following the Omarchy theme on this machine; omarchy-theme-set-herdr-app --activate looks like the switch (inferred).
