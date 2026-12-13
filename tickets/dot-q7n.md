---
id: dot-q7n
title: "lazy-lock.json pins 10 plugin commits that upstream branches no longer contain"
type: bug
status: open
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: dot-om7
labels: []
created: 2026-11-21
closed: null
close_reason: null
---

Lazy restore cannot check them out on a fresh install (conform.nvim, lazydev.nvim, lualine.nvim, nui.nvim, nvim-lint, nvim-treesitter, nvim-treesitter-textobjects, nvim-ts-autotag, plenary.nvim, ts-comments.nvim), so those plugins sit at newer commits than the lock says. Fix is a deliberate Lazy update and lockfile commit.
