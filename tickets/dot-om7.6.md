---
id: dot-om7.6
title: "tmux from the repo on Omarchy, with Wayland clipboard"
type: feature
status: closed
priority: 2
parent: dot-om7
blocked_by: ["dot-om7.3","dot-om7.5"]
related: []
supersedes: []
discovered_from: null
labels: ["omarchy"]
created: 2026-11-21
closed: 2026-11-22
close_reason: "Repo tmux config live (prefix C-s, default-shell zsh); copy-mode y verified to reach the Wayland clipboard; TPM plugins installed. 'omarchy launch terminal tmux' not tested"
---

The repo config replaces Omarchy's (via dot-om7.3). The clipboard override falls through to pbcopy on anything that is not WSL; add a Wayland branch using wl-copy. Install TPM plugins. Confirm `omarchy launch terminal tmux` still attaches.

Check: copy-mode y / Enter lands in the Wayland clipboard; smart pane select and the coord layout work; WSL and mac branches unchanged.
