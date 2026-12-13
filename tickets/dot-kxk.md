---
id: dot-kxk
title: "Replace Powerlevel10k with Starship"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "merged in PRs #14 and #16: Starship replaces Powerlevel10k with a tracked two-line config that follows the terminal theme; Ryan has it live and merged both"
---

## What to build
Ryan, 2026-12-13: "for dotfiles lets replace p10k w/ starship". Remove Powerlevel10k (instant-prompt block, plugin, p10k.zsh, the Omarchy colour-remap helper) and initialise Starship from zshrc. On Omarchy use the Starship config Omarchy ships at ~/.config/starship.toml, which uses the terminal palette and so follows the system theme. Install Starship on macOS through the Brewfile.

## Acceptance
- [ ] A new shell starts cleanly (`zsh -ic 'echo ok'`) and shows the Starship prompt
- [ ] No reference to p10k or Powerlevel10k is left outside the changelog and history
- [ ] Ryan opens a new terminal and accepts the prompt
