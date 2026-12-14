---
id: dot-6el.20
title: "Neovim: drop the Ruby, CMake and native Copilot extras"
type: task
status: closed
priority: 2
parent: dot-6el
blocked_by: []
related: []
supersedes: []
discovered_from: dot-6el.17
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 61 (owner approved, dot-q-d5070ab1ac28f820). Scratch-HOME checks in report-r2; owner already ran task nvim:restore."
---

Research: builds/dot-6el.17/report.md in the main checkout (paths relative to config/nvim). Owner pick dot-q-6d90c1a88833f03d (2026-12-13): drop Ruby, CMake and native Copilot. The other fourteen extras stay, Erlang included.

## Change
1. Remove `lazyvim.plugins.extras.lang.cmake` from `lazyvim.json`.
2. Remove `lazyvim.plugins.extras.ai.copilot-native` from `lazyvim.json`. Avante is separate and stays; say in the report whether anything else still starts a Copilot server after dot-6el.15 (which drops the separate Copilot Lua plugin).
3. Remove `lazyvim.plugins.extras.lang.ruby` from `lazyvim.json`, and with it the local Ruby server specs in `lua/plugins/lspconfig.lua` (Ruby LSP and Solargraph: removing only the extra would lift its Solargraph veto and could start a second server). Leave the Ruby formatter and linter mappings and the unrelated Ruby plugins unless they error without the extra; list what stays.

## Acceptance
- [ ] Headless Neovim from the worktree config starts with no errors and `lazyvim.json` lists fourteen extras.
- [ ] Opening a `.rb`, a `CMakeLists.txt` and an `.ex` file headless: no Ruby or CMake server is configured; ElixirLS still is.
- [ ] `config/nvim/lazy-lock.json` changes only by the pins the removed extras owned, or not at all; say which. `task ci:run` passes.
