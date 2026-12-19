---
id: dot-qlz
title: "Treat trash as a remover in the owner guard"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 129: trash and trash-put count as writers and removers in the owner guard."
stage: "end"
---

## For you
Agents can't move docket's records or their folders to the trash. Today the Claude Code guard doesn't know `trash` deletes files, so `trash ~/.local/share/docket` passes.
## Why now
The dot-dce build found it on 2026-12-19. `trash` and `trash-put` aren't in `WRITERS` in `agents/claude-hooks/docket-owner.py`, so the guard treats them as reads. These dotfiles alias `rm` to `trash`, so an agent that follows the house habit may reach for it. Pi's `check-file.py` already refuses it.
## Touches
`agents/claude-hooks/docket-owner.py`: add `trash` and `trash-put` to `WRITERS` and to the removers that dot-dce adds (`REMOVERS`), so a record, a store or a folder holding one is refused. Tests at the hook seam.
## Leaves alone
`gio trash` and other trash front ends (name them in the report if found), the shell guard's bare-`rm` rule, and the `rm` alias.
## How to check
In the test sandbox: `trash <data root>`, `trash <data root>/records/x` and `trash-put <repo>/.git/docket` are refused; `trash /tmp/x` passes. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small; it only adds refusals. It builds on dot-dce (PR open), so start after it merges.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
