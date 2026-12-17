---
id: dot-6el.17
title: "Research: enabled Neovim language packs for the owner to mark"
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
close_reason: "Research delivered (builds/dot-6el.17/report.md, read-only). Owner picked Ruby, CMake and native Copilot to drop in dot-q-6d90c1a88833f03d; the change is dot-6el.20."
---

Research: builds/dot-6el.3/report.md in the main checkout (paths relative to config/nvim). Owner pick dot-q-80f34ce20e9ae231 (2026-12-13). Pick 8. Read-only.

For each of the seventeen enabled LazyVim extras in lazyvim.json: what it adds (servers, formatters, plugins), whether anything local depends on it (keys, custom specs, mason lists; note that dropping clangd alone leaves mason-lspconfig provisioning it), and evidence of use from the repos under the development folder (count of files of that language by extension, no file contents). A table the owner can mark keep or drop. Change nothing.
