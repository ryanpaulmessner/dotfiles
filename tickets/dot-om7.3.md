---
id: dot-om7.3
title: "Per-platform symlinking that never nests into an existing config dir"
type: feature
status: closed
priority: 1
parent: dot-om7
blocked_by: ["dot-om7.1"]
related: []
supersedes: []
discovered_from: null
labels: ["omarchy"]
created: 2026-11-21
closed: 2026-11-22
close_reason: "Per-platform link set: ghostty/nvim/tmux replaced with timestamped backups, btop/lazygit/hammerspoon/wezterm skipped, no nested links. Unlisted real directories warn instead of failing, to avoid breaking sync on WSL/mac"
---

dot:symlink runs `ln -s -f <src> .` in ~/.config for every config/*. Where ~/.config/<tool> is already a real directory (nvim, tmux, btop, lazygit on Omarchy) this silently creates ~/.config/<tool>/<tool> and changes nothing. Make the list per-platform: on Omarchy skip hammerspoon, wezterm, btop, lazygit; for nvim and tmux move the existing directory to a timestamped backup, then link. Fail loudly if a target is a real directory that is not on the replace list.

Check: after `task dot:symlink` on Omarchy, ~/.config/nvim and ~/.config/tmux are links into the repo, backups exist, btop/lazygit untouched, no nested links. Ubuntu/macOS link set unchanged.
