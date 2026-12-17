---
id: dot-6el.8
title: "Retire Windows, WSL, native Ubuntu installs and WezTerm"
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
close_reason: "Merged in pull request 50 (owner approved, dot-q-be2726e1e784a825). Gate re-run by the coordinator; Mac side unverified (no Mac)."
---

Owner pick dot-q-c33a6407848d9c18 (2026-12-13): all five groups. Research: builds/dot-6el.2/report.md in the main checkout (decision table rows B1 to B7 and C1 to C11; line numbers at 9972ba0, re-find them at HEAD).

## Remove
1. Windows and WSL config delivery: the Windows-only tasks, OS detection branches for WSL and Windows in taskfiles and the installer, the WSL screenshot helper, the WSL performance plan and the WSL clipboard guide with their references.
2. WezTerm entirely, macOS included: config/wezterm, its symlink list entries and skips, the Brewfile cask, terminfo or installer steps only it needs, docs mentions. (This subsumes the Windows path matcher and tab title.)
3. The native Ubuntu installer target and apt tasks. Ubuntu CI stays (CI runs on Ubuntu): keep whatever CI itself needs.
4. WSL and Windows support claims in README, AGENTS.md, installer/README.md and agents/dev-root/AGENTS.md. Session notes and past decision records stay as history.

## Not in this ticket
- config/tmux/tmux.conf, including its Windows clipboard branch: ticket dot-6el.7 owns that file.
- The wider documentation rewrite (dot-6el.6 picks).

## Acceptance
- [ ] rg finds no WSL, wslpath, clip.exe, /mnt/c, wezterm or apt-target reference outside history (docs/sessions, tickets, builds, CHANGELOG.md, notes) and tmux.conf.
- [ ] On Omarchy: task --list parses, task doctor passes, a dry check of dot:symlink's platform list shows no WezTerm entry (do not run dot:symlink, install or sync), zsh -ic 'echo ok' starts cleanly, task ci:run passes.
- [ ] macOS code paths that remain are unchanged except for the WezTerm removal; say what could not be verified without a Mac, and what terminal the Mac install is left with (ask the coordinator if removing WezTerm leaves macOS with no configured terminal: do not pick a replacement yourself).
- [ ] Platform statement in AGENTS.md: Omarchy and macOS.

## Notes
- 2026-12-13 user: Owner pick 2026-12-13 (dot-q-08044e248bcdf24b): A, add Ghostty to the Mac install.
