---
id: dot-djo
title: "Owner guard counts removers only in command position"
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
close_reason: "Merged in PR 133: the docket-records guard counts removers and writers only in command position, and refuses find -exec/-execdir/-ok removals of records."
stage: "end"
---

## For you
Searching for the word `rm`, `unlink` or `trash` at a repo root works again. Today `rg -n rm .` and `grep -r unlink .` are refused there, as if they deleted the repo.
## Why now
dot-dce (PR 126) made the guard refuse removing a folder that holds docket records, and a repo root holds `.git/docket`. `removals()` and `destinations()` in `agents/claude-hooks/docket-owner.py` look at every word, not only the command name. So any bare `rm`, `unlink`, `shred`, `trash` or `trash-put` word makes the words after it count as removal targets. `echo rm .` was the old visible case; since dot-dce, so are searches. The coordinator checked the live guard on 2026-12-19: `rg -n rm .` and `grep -r unlink .` are refused at the dotfiles root, while quoted `rg -n 'rm -rf' .` passes. The dot-qlz build found the same with `grep -r trash .`.
## Touches
`agents/claude-hooks/docket-owner.py`: count a remover or writer only in command position. That means the first word of each simple command, after env assignments and known wrappers (`sudo`, `env`, `xargs`, `nice`, `timeout`, `command`, `exec`, `find -exec`), matching how the shell guard's walk finds commands. Tests at the hook seam.
## Leaves alone
What counts as a remover, and the record and folder checks themselves.
## How to check
At a configured repo root these pass: `rg -n rm .`, `grep -r unlink .`, `grep -r trash .` and `echo rm .`. These are still refused: `rm -rf .`, `sudo rm -rf .`, `xargs rm -rf <<< .`, `find . -delete`, `trash .` and `timeout 5 rm -rf .`. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
A wrapper the guard doesn't recognize would hide a remover from this check. The shell guard's existing walk still refuses bare `rm`, and the change keeps unknown wrappers' arguments checked, so this fails closed. It touches the same file as dot-1kz (held).
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
