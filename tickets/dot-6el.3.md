---
id: dot-6el.3
title: "Neovim plugins: upstream state, upgrades and community replacements"
type: decision
status: closed
priority: 2
parent: dot-6el
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "Owner picked all eight; carried out in the tickets filed from it."
---

## Question

Every plugin in config/nvim (lazy specs and lazy-lock.json). For each: what it does here, pinned commit date, upstream state today (active, slow, archived, abandoned: last commit and release dates, archived flag, open issue count as a signal), whether an upgrade is available and breaking, and the common community replacement where the plugin is abandoned or superseded (name it and say what migrating takes). Also: config for plugins no longer installed, Neovim version requirements against what Omarchy ships, and what Omarchy's own LazyVim setup already provides that this config duplicates. Use GitHub through gh api for repository facts; do not include anything private in requests. Do not run Lazy sync or update: read only.

Read-only research for the pruning map. Output: findings with evidence and a list of choices for the owner; nothing is removed or edited.

## Notes
- 2026-12-13 user: Owner pick 2026-12-13 (dot-q-80f34ce20e9ae231): all eight.
