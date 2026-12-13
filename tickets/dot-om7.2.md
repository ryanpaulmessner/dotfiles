---
id: dot-om7.2
title: "Package sync for Omarchy; stop apt:sync running on non-Debian Linux"
type: feature
status: closed
priority: 2
parent: dot-om7
blocked_by: ["dot-om7.1"]
related: []
supersedes: []
discovered_from: null
labels: ["omarchy"]
created: 2026-11-21
closed: 2026-11-22
close_reason: "taskfiles/pacman.yml added and idempotent; apt:sync is skipped on Omarchy (seen in task sync output). pspg is AUR-only and not installed: follow-up ticket"
---

taskfiles/apt.yml is gated only on platforms: [linux], so `task sync` would run `sudo apt` here. Gate it on Debian. Add taskfiles/pacman.yml with the Omarchy package list (zsh, go-task, git-delta, and whatever of the apt list Omarchy lacks; it already ships tmux, nvim, bat, rg, fd, fzf, eza, zoxide, lazygit, gh, btop, mise) installed via `omarchy pkg add`. Wire it into dot:install and dot:sync.

Check: `task pacman:sync` is idempotent; `task apt:sync` is a no-op on Omarchy.
