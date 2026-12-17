---
id: dot-7zo.9
title: "Park the foreman factory services"
type: decision
status: closed
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "three user services stopped and disabled; CLI and files kept"
---

## Question

Stop the factory and keep it from starting at login, without uninstalling it.

## Notes
- 2026-12-13 user: 2026-12-12: no sessions were live on tmux -L foreman. Ran systemctl --user disable --now foreman-web foreman-worker foreman-tmux; all three inactive and disabled, no foreman processes left. Release in ~/.local/lib/foreman, ~/.config/foreman and the unit files untouched. foreman check still passes from tickets/. Undo: systemctl --user enable --now foreman-web foreman-worker foreman-tmux.
