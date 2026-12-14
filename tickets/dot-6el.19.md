---
id: dot-6el.19
title: "Retire unused tool configs: Cargo, Go, pip, Zinit helper; skip Carapace and pg_format links on Omarchy"
type: task
status: closed
priority: 2
parent: dot-6el
blocked_by: []
related: []
supersedes: []
discovered_from: dot-6el.12
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 52 (owner approved, dot-q-c104784f981b41bb). Owner still has to remove the dangling links listed in the pull request."
---

Research: builds/dot-6el.12/report.md in the main checkout. Owner pick dot-q-781e67145f24f2c2 (2026-12-13): all six.

## Change
1. Cargo: remove `config/cargo/` (Cargo never reads the XDG path). Keep the sccache task in `taskfiles/rust.yml`. Do not merge its aliases or job count into any real Cargo config.
2. Go: remove `config/go/env.zsh` and stop linking `config/go` (nothing sources it). Keep the `.gitignore` line only if something still writes there; say which.
3. pip: remove `config/python/pip.conf` (pip does not look there). Do not move it into pip's search path.
4. Zinit: remove `config/zinit/github.zsh` (never sourced; would export credentials if it were). Keep root `zinitrc`.
5. Carapace: add `carapace` to the Omarchy skip list in the link task. Keep `config/carapace/` for macOS.
6. pg_format: add `pg_format` to the Omarchy skip list. Keep `config/pg_format/` for macOS.

## Acceptance
- [ ] The Omarchy link plan (read-only) no longer lists cargo, go, python, zinit, carapace or pg_format; macOS still links carapace and pg_format.
- [ ] A migration note for the owner: which `~/.config` links will dangle on this machine after merge and the exact command to remove each. The build does not touch `~/.config`.
- [ ] No remaining reference to the removed files outside history. `task doctor` logic and `task ci:run` pass.
