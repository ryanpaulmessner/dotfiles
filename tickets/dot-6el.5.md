---
id: dot-6el.5
title: "tmux: what a little-used setup needs"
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
close_reason: "Owner picked the trimmed setup; carried out in the ticket filed from it."
---

## Question

The owner keeps tmux but will use it little; Herdr is his daily driver. Inventory config/tmux: plugins (and their upstream state), key bindings, status line, scripts, airmux layouts and anything in aliases, zshrc or taskfiles that exists for tmux or for foreman's tmux server. For each: what it does, whether anything else depends on it, and whether a minimal setup would keep it. Propose two shapes with what each drops: minimal (sane defaults, his prefix and navigation keys, clipboard, no plugins) and trimmed (keep the two or three plugins that earn their place). Read only.

Read-only research for the pruning map. Output: findings with evidence and a list of choices for the owner; nothing is removed or edited.

## Notes
- 2026-12-13 user: Owner pick 2026-12-13 (dot-q-5f99f9ca78f15352): B, trimmed. Keep the plugin manager for the fuzzy window and pane picker and the output extractor (moved off Tab); drop the other plugins, status helpers, hub, duplicate keys and the Windows clipboard branch. Defaults stated in the question and not contested: keep the mux alias and layout, keep left and right landing on the top pane of the column, mouse selection copies at once.
