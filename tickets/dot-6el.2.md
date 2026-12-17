---
id: dot-6el.2
title: "WSL and Windows: every branch, file and doc that exists only for them"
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
close_reason: "Owner picked all five groups; carried out in the ticket filed from it."
---

## Question

Every place the repo special-cases WSL2 or Windows: OS detection branches in taskfiles and installer, clipboard and path helpers (clip.exe, wslpath, /mnt/c), WezTerm or Windows Terminal config, fonts or scripts for Windows, docs sections, AGENTS.md lines, CI matrix entries. For each: file and lines, what it does, whether removing it changes anything on Omarchy or macOS (show the shared code path), and anything shared that would break. Group into safe to remove, remove with a small edit to shared code, and entangled.

Read-only research for the pruning map. Output: findings with evidence and a list of choices for the owner; nothing is removed or edited.

## Notes
- 2026-12-13 user: Owner pick 2026-12-13 (dot-q-c33a6407848d9c18): all five. Remove Windows and WSL config delivery, the Windows path matcher and tab title part, the native Ubuntu installer target and apt tasks (Ubuntu CI stays), WSL docs and support claims (session notes and decision records stay), and WezTerm entirely, macOS included.
