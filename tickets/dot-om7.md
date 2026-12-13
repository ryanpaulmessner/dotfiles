---
id: dot-om7
title: "Omarchy as a first-class platform alongside darwin and ubuntu"
type: epic
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: [omarchy]
created: 2026-11-21
closed: null
close_reason: null
---

One master, no branch or fork: Omarchy becomes a third PLATFORM. Decisions (user, 2026-11-21): zsh + zinit is the shell; mise is the version manager here (asdf stays on WSL/mac); the repo's tmux and nvim replace Omarchy's (originals backed up); Omarchy keeps its own btop and lazygit; Ghostty becomes the default terminal with a tracked config; the live checkout is ~/dev/dotfiles on the Omarchy drive. Plain Arch stays unsupported.

Done when a fresh `./setup.sh` on Omarchy completes, `zsh -ic 'echo ok'` is clean, tmux and nvim run from the repo config, and WSL/mac behaviour is unchanged.
