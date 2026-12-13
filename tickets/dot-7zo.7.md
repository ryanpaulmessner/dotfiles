---
id: dot-7zo.7
title: "Which tmux-bound tools are replaced, kept for plain Ghostty, or dropped?"
type: decision
status: closed
priority: 2
parent: dot-7zo
blocked_by: ["dot-7zo.4"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "fix editor variables for both, delete dead tmux helpers, remove coord and its airmux file, keep plugins"
---

## Question

Per tool from the inventory: replace with a Herdr equivalent, keep tmux-only, or remove. tmux itself stays installed.

## Notes
- 2026-12-13 user: 2026-12-12 user accepted the recommendation: make the three *_EDITOR variables work in both Herdr and tmux; delete fta/ftk, the tat binding, config/sesh and the muxconfig alias; remove the coord alias and config/airmux/coordinator.yml; leave the tmux plugins for use from Ghostty. To be built with the Herdr spec, not yet done.
