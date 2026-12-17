---
id: dot-7zo.4
title: "Which tmux-bound pieces of dotfiles does Herdr cover?"
type: decision
status: closed
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "no auto-attach; only the tmux popup editor variables break in Herdr; plugin-by-plugin table in the report"
---

## Question

Inventory tmux-dependent parts of ~/dev/dotfiles: the 14 tpm plugins, sesh, airmux, config/zsh/tmux.zsh, the tmux display-popup *_EDITOR variables, nvim vim-tmux and tmux_resizer, scripts/tmux-smart-select-pane.sh, tmux-open-nvim, taskfiles/tmux.yml. For each: what it does, whether it works inside a Herdr terminal, and the Herdr feature or Herdr-friendly tool that would replace it.

## Notes
- 2026-12-12 research: report at builds/dot-7zo.4/report.md. No shell auto-attaches to tmux. Only breakage in a Herdr terminal: `config/zsh/editor.zsh` sets ELIXIR/PLUG/ECTO_EDITOR to `tmux display-popup`. Redundant in Herdr: sessionist, tmux-ff, choose-tree, copycat, yank, better-mouse-mode, battery/online-status. No Herdr answer: tmux-thumbs hints, extrakto, vi copy mode, one-shot popups, equalize/rotate/last-pane, prefix chords. Already dead: fta/ftk, tat binding, config/sesh, muxconfig path. Gotchas: taskfiles/tmux.yml tasks skip silently outside tmux; no pane.resize key in keys.json; global alt-l may shadow avante; herdr.dev/llms.txt documents the terminal herdr, not the app, and the app does not read ~/.config/herdr/config.toml.
