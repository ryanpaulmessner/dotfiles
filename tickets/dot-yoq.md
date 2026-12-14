---
id: dot-yoq
title: "Omarchy zsh lost the house Starship prompt"
type: bug
status: closed
priority: 0
parent: null
blocked_by: []
related: ["dot-6el.10"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 67 (owner approved, dot-q-42d33882c06ec477). Verified live: a new zsh in the main checkout's environment selects the house Starship config."
---

Owner report (2026-12-13, chat): 'starship is broken now, my prompt got reset somehow'. Cause: pull request 56 (dot-6el.10, commit 4872002) made zshrc use Omarchy's stock Starship preset on Omarchy and unset the house selection. The owner wants his own prompt.

## Acceptance

- A new zsh on Omarchy uses config/starship/starship.toml again, with no startup diagnostics.
- The font and colour changes from pull request 56 stay.
- Docs no longer say the prompt is Omarchy's stock one.
