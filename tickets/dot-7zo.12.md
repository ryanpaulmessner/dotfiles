---
id: dot-7zo.12
title: "Remove dead tmux helpers and the foreman restart alias"
type: chore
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
close_reason: "Dead tmux helpers, sesh config, muxconfig, coord and the airmux layout removed; tmux otherwise unchanged; merged as dotfiles PR #5."
---

## What to build

Spec: `docs/specs/herdr-workspace.md`, decisions 10 to 12. Delete the `fta` and `ftk` functions, the `tat` key binding, the unused sesh config, the `muxconfig` alias, the `coord` function and the airmux coordinator layout. tmux, its config and its plugins are otherwise unchanged.

## Acceptance

- [ ] `type fta ftk coord muxconfig` reports all four missing in a new shell.
- [ ] The sesh config and the airmux coordinator layout are gone from the repo.
- [ ] A tmux session started from Ghostty still loads its plugins and key bindings other than `tat`.
- [ ] `zsh -ic 'echo ok'` starts cleanly and `task ci:run` passes.
