---
id: dot-4jl
title: "Declare the guard's Docket contract version at install"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-22
close_reason: "Merged and installed. task claude:hooks wrote the version 1 declaration, and the Docket consumer check no longer reports the guard hook."
---

## For you
Docket can install again once this is in place, because dotfiles tells it which version of its settings the shell guard supports.

## Why now
Docket's installer now refuses to run until each tool that reads its output declares a supported contract version. The dotfiles guard declares none. On 2026-12-22 this stopped a Docket install on macOS.

## Touches
The hook installation tasks, a small check of the guard against contract version 1, `task doctor`, their tests and the agent hook docs. When the check passes, installation writes `{"version":1}` to `~/.config/docket/consumer-contract/guard-hook.json`.

## Leaves alone
What the guard allows or refuses, the launcher's own declaration, and Docket's installer. Nobody writes the file by hand.

## How to check
In a scratch home, installation writes the file only when the guard accepts every version 1 settings key, and writes nothing when a key is unsupported. On a real machine, Docket's installer no longer names the guard hook. `task doctor` reports a missing or outdated declaration.

## Risk or cost
Low. A wrong declaration would let Docket install a version the guard can't read, and the guard would then refuse Docket commands. The check before writing prevents that.

## Visual change
No

## Details
Contract version 1 keys from `docket guard paths --json`: checkout, config, data, data_root, git_common, owner_commands, owner_flags, owner_ui_send, projects, projects_local. The guard already accepts all ten since dot-rd7, so no guard change is expected. The skills installer writes the matching launcher declaration separately; Docket needs both.

## Notes
- 2026-12-22 docket: Backlog: Created without an approved epic
