---
id: dot-7zo.6
title: "How do build sessions run in Herdr: port dispatch, adopt Herdr's method, or drop it?"
type: decision
status: closed
priority: 2
parent: dot-7zo
blocked_by: ["dot-7zo.10","dot-7zo.2","dot-7zo.5"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "thin dispatch and orient skills over hc; builds are labelled child terminals in their own spaces; chat for questions; user pushes"
---

## Question

Given what Herdr offers natively, decide the coordinator-to-builder method and which house skills are rewritten, replaced or retired.

## Notes
- 2026-12-13 user: 2026-12-12 user: accepted the recommendation. dispatch and orient are rewritten as thin skills over hc: each build is a child of the coordinator started with hc run --bg, in its own visible space (herdr.space label), labelled with its ticket id; it reports back with hc send; questions reach the user through the coordinator in chat; the user pushes; pi-window, pi-wait, pi-pane and the other tmux launcher scripts are deleted. One builder template in ~/.config/herdr-core/templates carries the standing rules. Skills commit 5db2b62 in ~/dev/utils/skills already parked the board text. pi starts again after removing npm:pi-web-search from ~/.pi/agent/settings.json.
