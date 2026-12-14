---
id: dot-6el.10
title: "Omarchy: let fonts, prompt and palettes follow the desktop"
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
close_reason: "Merged in pull request 56 (owner approved, dot-q-c82beb788684a917). Live shell starts clean after the update. No screenshots, live theme switch and macOS unverified."
---

Research: builds/dot-6el.4/report.md in the main checkout (O = /usr/share/omarchy, C = repo config, D = taskfiles/dotfiles.yml). Owner pick dot-q-11d86df6132e63f2 (2026-12-13). Picks 2, 5 and 6.

## Change
- Ghostty: remove the fixed font settings from house.conf so the font follows Omarchy; keep the split and tab shortcuts and the include order.
- Prompt: use Omarchy's stock prompt on Omarchy in place of the segmented Starship config. Find what stock is (O/config and the default bashrc or zsh setup) and how the repo's zshrc should defer to it. macOS keeps the current prompt unless stock is portable; say which.
- Delta and bat: remove the fixed dark themes so they follow the terminal palette or Omarchy's theme hook; show both in a dark and a light theme.

## Acceptance
- [ ] zsh -ic 'echo ok' starts cleanly from the worktree's files (ZDOTDIR or explicit sourcing in a scratch shell; do not relink the live files).
- [ ] Before and after captures or text renders of the prompt, a delta diff and bat output, in one dark and one light Omarchy theme if switching themes can be done without changing the owner's live theme; otherwise say what was not shown.
- [ ] task ci:run passes. Installer text that mentions the old prompt is corrected.
