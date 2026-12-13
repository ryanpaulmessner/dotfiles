---
id: dot-om7.7
title: "Neovim from the repo on Omarchy"
type: feature
status: closed
priority: 3
parent: dot-om7
blocked_by: ["dot-om7.3","dot-om7.4"]
related: []
supersedes: []
discovered_from: null
labels: ["omarchy"]
created: 2026-11-21
closed: 2026-11-22
close_reason: "Repo nvim config linked; plugins installed; clipboard provider wl-copy OK; plain start leaves lazy-lock.json untouched. Interactive session and Mason installs not exercised"
---

The repo config replaces Omarchy's LazyVim (via dot-om7.3). Known trade-off accepted by the user: it pins tokyonight, so Neovim stops following Omarchy theme changes. Clipboard provider must be wl-clipboard here.

Check: `nvim --headless '+Lazy! sync' +qa` exits clean; :checkhealth has no errors for clipboard, treesitter, LSP; yank reaches the system clipboard.
