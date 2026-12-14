---
id: dot-6el.11
title: "Omarchy: try the packaged Neovim against the pinned plugins; retire nightly if it passes"
type: task
status: closed
priority: 2
parent: dot-6el
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Trial done, no change: owner chose to keep the mise/asdf Neovim on both platforms (dot-q-531405f3ae237529). Packaged 0.12.6 loaded all 70 pins with no new health errors; recorded in builds/dot-6el.11/report.md."
---

Research: builds/dot-6el.4/report.md in the main checkout (O = /usr/share/omarchy, C = repo config, D = taskfiles/dotfiles.yml). Owner pick dot-q-11d86df6132e63f2 (2026-12-13). Pick 4. The house Neovim config stays; only the binary source changes.

## Change
- Find how nightly is installed on Omarchy today (mise, bob, a task) and what version the package provides (pacman -Q neovim).
- Start the packaged binary headless against a copy of config/nvim with its lockfile, in scratch XDG config, data, state and cache folders: restore pinned plugins there, load every plugin, run checkhealth, open one file of each main language. Never write to the live nvim data folder or the tracked lazy-lock.json.
- If it passes: remove the nightly install path on Omarchy from tasks and tool versions; macOS unchanged unless the same holds, say which. If it fails: list each failure with the plugin and the minimum version it needs, change nothing, and report.

## Acceptance
- [ ] The scratch run's commands and output are in the report; lazy-lock.json is byte-identical before and after.
- [ ] task ci:run passes.
