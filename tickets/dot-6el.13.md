---
id: dot-6el.13
title: "Docs: fix wrong statements, remove Beads leftovers, archive session notes"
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
close_reason: "Merged in pull request 55 (owner approved, dot-q-b7c458c042eec009). Links check 0 broken, leak scan clean, gate passes on combined master."
---

Research: builds/dot-6el.6/report.md in the main checkout. Owner pick dot-q-1c93683e4d758a80 (2026-12-13). Picks 1, 2, 3, 4 and 5.

## Change
1. Installer prints a Powerlevel10k guide though the shell uses Starship: correct or remove it (another ticket, dot-6el.10, moves Omarchy to the stock prompt: write the text so it is true either way, or name the prompt per platform). README says sync skips packages though it runs all three package tasks and relinks: make the text match the task.
2. Beads: remove .agents/skills/beads, its metadata, and the four Beads entries in .codex/hooks.json (keep the file valid and any non-Beads hooks). Keep the never-run-bd rule and the protective ignores. Update the AGENTS.md Beads section.
3. Session notes: keep in docs/sessions the four the report names (the linked retro, installer history, Herdr decisions, the June migration); git mv the others to docs/sessions/archive/; fix every link (.gitleaksignore paths included: check whether its entries are path-bound and update them so task dot:leaks still passes).
4. One optional section for the mux alias and its layout, including that it assumes the dotfiles checkout location.
5. macOS: state what the Mac install wires today (the terminal is changing to Ghostty in dot-6el.8; write Ghostty, unverified on a Mac) and asdf, without promising more.

## Not here
WSL, Windows and WezTerm text (dot-6el.8); tmux key docs (dot-6el.7).

## Acceptance
- [ ] Every relative link in README, AGENTS.md, installer/README.md and docs/ resolves (script the check, show output).
- [ ] task dot:leaks and task ci:run pass. .codex/hooks.json parses.

## Notes
- 2026-12-13 user: Changed by a later owner pick (dot-q-c171ef3d414b6ee1): the mux alias and layout are being removed in dot-6el.18, so item 4 here is dropped: do not add a mux section; remove mux mentions that dot-6el.18 does not already own (README is dot-6el.18's; leave it).
