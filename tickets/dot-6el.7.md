---
id: dot-6el.7
title: "tmux: trim to the owner's keys plus two plugins"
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
close_reason: "Merged in pull request 53 (owner approved, dot-q-7d568ccf5c913c39). Combined master passes task ci:run on a clean checkout. No screenshot; macOS unverified."
---

Owner pick dot-q-5f99f9ca78f15352 (2026-12-13): trimmed. Research: builds/dot-6el.5/report.md in the main checkout (line references are to config/tmux/tmux.conf at 7fa905d).

## Keep
Platform setup and local override hook; terminal features; both prefixes (Ctrl-S, Ctrl-Z) and pass-through; smart pane navigation and its script (left and right keep landing on the top pane of the column); splits, swap, resize, break, zoom, tile, rotate; last-window on Tab, the window tree, reload; vi selection; native clipboard (pbcopy on macOS, wl-copy on Wayland, tmux buffer otherwise); mouse on, and a mouse drag copies at once through an explicit binding; palette, active border, session, windows and clock in the status line; the mux alias and its layout; editor and shell integrations that do not depend on plugins.

## Keep as plugins (through the plugin manager, installed explicitly, startup guarded)
- the fuzzy window and pane picker
- the output extractor, moved off Tab (to F) so last-window works

## Remove
The other eleven plugin declarations and their options and status tokens (sensible, online status, sessionist, copycat, yank after the explicit copy bindings exist, prefix highlight, better mouse mode, mode indicator, open-nvim, thumbs, battery); the automatic clone of the plugin manager on startup; the hub status command; the five-second status refresh; duplicate zoom arrows and the earlier Ctrl-L clear binding; the edit-config split, reorder keys and the session picker on S; the Windows clipboard branch.

## Acceptance
- [ ] tmux starts cleanly on Omarchy with no plugins installed and again after installing the two (tmux -f in a scratch server on a separate socket; never touch the owner's running tmux server).
- [ ] Each kept key works in the scratch server; y, Enter and mouse drag reach the Wayland clipboard.
- [ ] Plugin tasks in taskfiles still work for the two plugins; nothing references a removed plugin (rg).
- [ ] KEYBINDINGS.md and README tmux sections match.
- [ ] macOS paths unverified: say so.
