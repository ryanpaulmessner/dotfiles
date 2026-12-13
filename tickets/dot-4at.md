---
id: dot-4at
title: "Decide zsh formatting: shfmt corrupts zsh, so dprint no longer formats .zsh"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-10-16
closed: 2026-12-13
close_reason: "decided: zsh files stay unformatted; shfmt still corrupts zsh at the pinned and packaged versions; recorded in AGENTS.md (PR for fix/backlog-small)"
---

Proven: shfmt -ln zsh rewrites ${widgets[complete-word]} to ${widgets[complete - word]} in scripts/profile-completion.zsh. .zsh removed from the dprint exec shfmt exts. Options: leave unformatted, or find a zsh-safe formatter.
