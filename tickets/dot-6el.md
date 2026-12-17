---
id: dot-6el
title: "Prune dotfiles to what is still used on Omarchy and macOS"
type: epic
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:map"]
created: 2026-12-13
closed: 2026-12-14
close_reason: "All child tickets closed. README updated for a reader in pull request 82 (version managers per platform, current Neovim AI plugin, how Omarchy configs are linked, pointers to the backup guide and agent hooks)."
---

Owner request 2026-12-13. The repo carries years of tools and platform branches. Find what is old, unused or vestigial and let the owner pick, item by item, what stays. To be worked as a wayfinder map: research first, then the owner chooses; nothing is removed without his pick.

## Destination

A pruned dotfiles repo for two platforms (Omarchy and macOS), with documentation that matches it. Reached through a list of keep / trim / remove decisions the owner has made, then tickets to carry them out.

## Notes

- Platforms are now Omarchy and macOS only. WSL2 and Windows are no longer used: their branches, installer paths, clipboard and path handling, and docs can go.
- tmux stays, but will be used little: keep it working, question the size of its config and plugin set.
- Research is read-only inventory with evidence (last use, last upstream commit, what references it). Removal happens only in later tickets.
- The repo is public and live: see AGENTS.md.

## Decisions so far

- Documentation sweep (dot-6el.6): all six picked; dot-6el.13 (fixes, Beads, session archive, mux, macOS wording), dot-6el.14 (roadmap list, research).
- Neovim plugins (dot-6el.3): all eight picked; dot-6el.15 (removals and swaps), then dot-6el.16 (upgrade pass), dot-6el.17 (language pack list, research).
- Mac terminal after WezTerm: Ghostty, added in dot-6el.8.
- Omarchy fit (dot-6el.4): all seven changes picked; carried out in dot-6el.9 (links and herdr copy), dot-6el.10 (font, prompt, palettes), dot-6el.11 (packaged Neovim), dot-6el.12 (optional tool configs, research).
- WSL and Windows retirement (dot-6el.2): all five groups go, including the native Ubuntu installer target and WezTerm on every platform; carried out in dot-6el.8.
- tmux: what a little-used setup needs (dot-6el.5): trimmed. Owner's own keys plus two plugins (picker, extractor); carried out in dot-6el.7.

## Not yet specified

- Inventory of everything tracked (root files, config/ folders, taskfiles, installer, scripts, docs): what each is for, whether anything still uses it, on which platform.
- Neovim plugin inventory: each plugin's upstream state (active, archived, abandoned), available upgrades, and the common community replacement where one exists.
- Omarchy suitability survey: what works well with Omarchy, what fights it or duplicates what it ships, what is skipped there today and why.
- Documentation sweep: README, AGENTS.md, KEYBINDINGS.md, installer/README.md, docs/ (plans and sessions), and the legacy Beads and asdf references, brought in line with what remains.
- macOS: what can still be verified without a Mac at hand.

## Out of scope
