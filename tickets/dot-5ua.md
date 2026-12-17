---
id: dot-5ua
title: "Prompt, tmux and Neovim follow the Omarchy system theme"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-11-22
closed: 2026-12-13
close_reason: "Owner confirmed the live theme switch (dot-q-967d96e352df7821, accept): tmux and prompt recolour, Neovim follows after reopening. Code merged in pull request 20."
---

User request 2026-11-22: roll our own links to the Omarchy theme instead of installing omarchy-zsh (its setup overwrites ~/.zshrc and it carries no theme bridge). Ghostty already loads the live theme palette. p10k uses fixed 256-colour codes, tmux has hard-coded Tokyo Night hex values, Neovim pins tokyonight-moon.

## Acceptance
- [ ] On Omarchy, p10k segment colours use the terminal's 16 theme colours; other hosts unchanged
- [ ] tmux status, borders and messages use the 16 theme colours
- [ ] Neovim loads the Omarchy theme's neovim.lua when present; tokyonight-moon elsewhere
- [ ] Switching the Omarchy theme changes prompt and tmux in open terminals without a restart

## Notes
- 2026-11-22 user: 2026-11-22: built. config/zsh/omarchy-theme.zsh (called from zshrc after p10k.zsh), tmux.conf palette names, nvim plugins/omarchy-theme.lua + guard in tokyonight.lua. Checked: new interactive zsh maps all 125 fixed codes and the git formatter escapes; running tmux server took the styles; headless nvim reports tokyonight-night from the Omarchy spec. Not yet checked: a live theme switch by eye, and a light theme.
