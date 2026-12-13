---
id: dot-7zo.11
title: "Editor variables open Neovim in Herdr and in tmux"
type: task
status: closed
priority: 2
parent: dot-7zo
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Editor variables route to a Herdr pane, the tmux popup, or the current terminal; verified in real terminals; merged as dotfiles PR #5. Ticket's expected failing baseline was not reproduced; nvr override in tmux left as is."
---

## What to build

Spec: `docs/specs/herdr-workspace.md`, decision 9. `ELIXIR_EDITOR`, `PLUG_EDITOR` and `ECTO_EDITOR` open Neovim at the file and line: inside tmux as the popup they are today, inside a Herdr terminal in a new Herdr pane or float, and outside both as plain Neovim in the current terminal. The exact Herdr command (pane, float or tab) is the builder's choice, made by trying them.

## Acceptance

- [ ] Baseline recorded: inside a Herdr terminal the current `ELIXIR_EDITOR` command exits 1.
- [ ] Inside a Herdr terminal, running it opens Neovim at the given file and line.
- [ ] Inside tmux, it still opens the popup.
- [ ] Outside both, it opens Neovim in the current terminal.
- [ ] `zsh -ic 'echo ok'` starts cleanly and `task ci:run` passes.
