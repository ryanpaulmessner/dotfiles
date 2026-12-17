---
id: dot-q7n
title: "lazy-lock.json pins 10 plugin commits that upstream branches no longer contain"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: dot-om7
labels: []
created: 2026-11-21
closed: 2026-12-13
close_reason: "premise corrected: no pinned commit is missing upstream; a first launch on an empty machine rewrote 16 pins before LazyVim had loaded all specs. task nvim:restore now bootstraps against a disposable copy of the lock, restores to the tracked file and verifies all 70 plugin HEADs (PR for fix/dot-q7n-lazy-lock)"
---

Lazy restore cannot check them out on a fresh install (conform.nvim, lazydev.nvim, lualine.nvim, nui.nvim, nvim-lint, nvim-treesitter, nvim-treesitter-textobjects, nvim-ts-autotag, plenary.nvim, ts-comments.nvim), so those plugins sit at newer commits than the lock says. Fix is a deliberate Lazy update and lockfile commit.
