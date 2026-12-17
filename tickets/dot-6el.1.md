---
id: dot-6el.1
title: "Inventory: what every tracked thing is for and whether anything still uses it"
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
close_reason: "Owner picked all six; carried out in the ticket filed from it."
---

## Question

Everything tracked at the top level and one level down (root dotfiles, each config/<tool>/, taskfiles, installer, scripts, bin, agents, docs, .github, hidden tool files). For each: what it is for, which platform it serves (Omarchy, macOS, WSL or Windows, any), what references it (symlink lists in taskfiles, sourcing in zshrc and friends, CI), whether the tool is installed and used on this machine (binary present, config linked, shell history or recent file times where that is cheap and not private), last meaningful commit date. End with three lists: clearly live, clearly dead (nothing references it), and unclear (needs the owner). Do not read CHANGELOG.md.

Read-only research for the pruning map. Output: findings with evidence and a list of choices for the owner; nothing is removed or edited.

## Notes
- 2026-12-13 user: Owner pick 2026-12-13 (dot-q-c171ef3d414b6ee1): all six, including the mux alias and layout.
