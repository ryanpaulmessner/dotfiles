---
id: dot-oqs
title: "Port from the work fork: symlink guard, Ghostty tmux features, WezTerm removal"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-11-22
closed: 2026-12-13
close_reason: "Ported what still applied: a test for the symlink data-loss guard and tmux terminal features for Ghostty. The rest is decided under dot-6el."
---

Work fork (refs/remotes/work/master, 11 commits ahead of the split at e01b0f6) changes not taken on 2026-11-21, when only tmux automatic-rename off was ported because foreman and dispatch match build windows by name:
- fix(task): symlink skips files missing from the repo instead of deleting ~/.<file> (data-loss fix; conflicts with the uncommitted Omarchy edits to taskfiles/dotfiles.yml)
- tmux terminal-features for xterm-ghostty; Ghostty config and keybindings; WezTerm removed (dot-2dj)
- config/zsh/git.zsh: gc unalias for Gas City, gct alias
Never take: the work identity in gitconfig, AIRMUX_COMMAND for the ihs socket, [beads] role.

## Notes
- 2026-12-13 user: 2026-12-13 claude: symlink guard ported (fix/backlog-small). Still open, for Ryan: tmux xterm-ghostty terminal-features (test sync and hyperlinks in real Ghostty first); WezTerm removal (still delivers the Windows config from WSL: needs his Windows terminal decision); git.zsh gc unalias not needed here. Never take: work identity, Airmux socket, beads role.
- 2026-12-13 user: 2026-12-13: symlink guard was already on master; added its scratch-home test and the Ghostty tmux terminal features. WezTerm, Windows delivery and the other fork candidates move to the pruning epic dot-6el.
