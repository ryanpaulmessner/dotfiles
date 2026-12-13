---
id: dot-vi4.10
title: "What do the graph and progress views look like and how do you move through them?"
type: decision
status: closed
priority: 2
parent: dot-vi4
blocked_by: ["dot-vi4.13","dot-vi4.3","dot-vi4.7","dot-vi4.8"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:prototype"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "prototype accepted and in interim use: layered right-angle graph, dashboard, questions screen with evidence and answer cards, ticket and document drawer; questions first-class with history"
---

## Question

Build rough variants of the dependency graph, the ready frontier and the progress view from real ticket data, run ux-critique, and have the user choose.

## Notes
- 2026-12-13 user: 2026-12-12 drawing probe passed: a Herdr app mod draws stroked cubic bezier edges (PathBuilder.stroke + window.paint_path), highlights a selected node's edges and fades the rest, and pulses a building node natively. Throwaway mod at ~/.config/herdr-app/mods/docket-proto (main.js, graph.py stand-in for docket graph --json), open as tab 'docket prototype'. Known rough spots: edges that skip layers cut straight across nodes; ticket body shown as raw Markdown; no pan/zoom yet (scroll only). Awaiting user reaction.
- 2026-12-13 user: 2026-12-12 user verdict: the prototype is good and is to be used now as the interim view. Chosen: layered graph with right-angle rounded edges, one track per bundle, solid lines, arrowheads at the receiving ticket (Sugiyama-style waypoints and ordering sweeps); dashboard; Questions screen with evidence (documents and tickets) and links both ways; drawer for full ticket text and documents rendered as Markdown. Decided for docket: (1) answering on a card sends the answer back to the asking session; card shapes for common asks: confirm (accept a recommendation), single choice, multi-select, free text, plus ask-for-evidence and not-now; (2) questions are first-class like tickets, with kept history of questions and decisions, traceable for retros; (3) viewing state charts in the tool is a possible later addition. Interim mod: ~/.config/herdr-app/mods/docket-proto (questions.json store, answer.py delivers with hc send).
