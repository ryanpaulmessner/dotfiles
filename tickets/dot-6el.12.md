---
id: dot-6el.12
title: "Research: which optional tool configs have a consumer"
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
close_reason: "Research delivered (builds/dot-6el.12/report.md, read-only, no code). Owner picked all six in dot-q-781e67145f24f2c2; the change is dot-6el.19."
---

Research: builds/dot-6el.4/report.md in the main checkout (O = /usr/share/omarchy, C = repo config, D = taskfiles/dotfiles.yml). Owner pick dot-q-11d86df6132e63f2 (2026-12-13). Pick 7. Read-only.

For carapace, Cargo, Go, pip, pg_format and the Zinit helper configs under config/ and the root files: is the tool installed on Omarchy (command -v, pacman -Q, mise ls), does it read this path (its documented config search path, checked against primary docs), and does anything in the repo or shell startup reference it. One row each: keep, remove, or unclear, with evidence. Then choices for the owner. Change nothing.
