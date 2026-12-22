---
id: dot-d8g
title: "Keep Mac shortcuts when linking Herdr app files"
type: bug
status: in_progress
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: null
close_reason: null
---

## For you
`task doctor` passes on your Mac without replacing your Cmd shortcuts in Herdr.

## Why now
On 2026-12-21 doctor's only failed check on macOS was the Herdr app links: AGENTS.local.md is missing, keys.json is a local file, and the copy mod is linked as a whole folder. The tracked keys.json uses Alt and Ctrl shortcuts; the local one uses Cmd shortcuts for tabs, panes and spaces. Linking the tracked file would replace them.

## Touches
How dotfiles tracks Herdr keys per platform, scripts/config-files.sh and its doctor check, and docs/config-links.md. After that, an owner step to migrate the links on the Mac.

## Leaves alone
Omarchy's shortcuts and links, the live Herdr files until the owner step, and the Ghostty and tmux links.

## How to check
On macOS, doctor's config file check passes and Cmd shortcuts still work in Herdr. On Omarchy, the check and shortcuts are unchanged.

## Risk or cost
Low to medium. A wrong link would change shortcuts in the running app, so back up the local keys.json first.

## Visual change
No

## Notes
- 2026-12-21 docket: Backlog: Created without an approved epic
