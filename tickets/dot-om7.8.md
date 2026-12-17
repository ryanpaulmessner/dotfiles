---
id: dot-om7.8
title: "Ghostty as the default terminal with a tracked config"
type: feature
status: closed
priority: 3
parent: dot-om7
blocked_by: ["dot-om7.3"]
related: []
supersedes: []
discovered_from: null
labels: ["omarchy"]
created: 2026-11-21
closed: 2026-11-22
close_reason: "Ghostty installed and default terminal; config/ghostty validates; effective config shows Omarchy stock + house.conf + live theme. Not checked visually; FiraCode not installed so JetBrainsMono is used"
---

Un-parks docs/ghostty-integration-plan.md for Linux. Install with `omarchy install terminal ghostty` (sets Super+Return). Add config/ghostty/config mirroring the WezTerm look and bindings from that plan. Probe how Omarchy writes ~/.config/ghostty (theme include) before linking, so the tracked config layers on it instead of fighting it.

Check: Super+Return opens Ghostty running zsh; font and keybindings match the plan; `omarchy theme set` still restyles it or the limitation is documented.
