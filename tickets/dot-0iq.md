---
id: dot-0iq
title: "Put coordinator-start on PATH so coord works on the Mac"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in pull request 6 with all 11 checks passing. task dot:symlink links coordinator-start and task doctor checks it. The owner still has to run task dot:symlink once on this Mac. Not tested on Omarchy."
---

## For you
On this Mac, `coord` and `coordinator-start` work from any shell.

## Why now
You ran `coordinator-start` to replace the Codex coordinator and got "command not found". dot-7w4 assumed the skills script is linked into ~/.local/bin, but no such link exists here, so `coord` cannot start or focus any coordinator.

## Touches
Whatever installs the link: the dotfiles or skills install task that should put `coordinator-start` from the skills repo dispatch scripts into ~/.local/bin, plus a `task doctor` check that it resolves. No machine-specific paths in the public repo.

## Leaves alone
The `coord` function logic, the script itself, running sessions.

## How to check
In a new shell, `command -v coordinator-start` resolves to the skills script and `coord --help` or a dry focus reaches it. `task doctor` flags a missing link. Same result on Omarchy.

## Risk or cost
Low. A wrong link only breaks `coord`, which is already broken here.

## Visual change
No

## Notes
- 2026-12-17 user: Link target: ~/.local/bin/coordinator-start must point at the house link ~/.claude/skills/dispatch/scripts/coordinator-start, not the skills main checkout copy. On 2026-12-17 the chat suggested ~/dev/skills/skills/dispatch/scripts/coordinator-start; that copy is older, has no tab renaming, and started t2b in an unnamed tab. Related: skills sk-g3x (owner drives this machine's skills adoption himself).
- 2026-12-17 coordinator: The coordinator is making this change itself in the dotfiles-coord-path worktree.
- 2026-12-17 user: Correction: the link check already passes on this Mac, so the owner does not need to run task dot:symlink for it.
