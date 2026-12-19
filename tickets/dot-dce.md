---
id: dot-dce
title: "Guard folders that contain docket's records against moves and removals"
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
close_reason: "Merged in PR 126: docket-owner.py refuses removing or moving a folder that is or contains docket's data root or a configured repo's git docket store."
stage: "end"
---

## For you
Agents can't move or delete a folder that holds docket's records, such as docket's whole data folder or the repo's Git folder. Today the guard protects the records themselves, but not the folders around them.
## Why now
The skills coordinator found it while probing sk-fs1 on 2026-12-19. The coordinator reproduced it against the live `docket-owner.py`:
- Allowed (exit 0): `mv ~/.local/share/docket /tmp/x`, `mv --target-directory=/tmp/x ~/.local/share/docket`, `mv ~/.local/share /tmp/x`, `mv <repo>/.git/docket /tmp/x`, `mv <repo>/.git /tmp/x`, `/usr/bin/rm -rf ~/.local/share/docket`.
- Refused: `/usr/bin/rm -rf ~/.local/share/docket/records` and `mv -t /tmp/x ~/.local/share/docket/records`.

So a write or removal aimed at a protected store is refused, but one aimed at a folder containing it passes. Pi's `check-file.py` refuses this since sk-fs1 (skills PR 219), so only Claude Code has the gap. It's a hole in a mistake guard rather than an identity check, but one `rm -rf` or `mv` would lose every approval and record.
## Touches
`agents/claude-hooks/docket-owner.py`: when a `mv` operand or a remover's target (`rm`, `rmdir`, `find -delete`, and any other `WRITERS` member that removes) resolves to a folder that contains a protected path, refuse it. Protected paths are docket's data root, its records and approvals stores, and Git's `docket/*` entries under the common directory. Use the same `guard paths` answer and MINIMUM fallback that are used today. Tests at the hook seam for each allowed case above, refused after the change.
## Leaves alone
Writes into unrelated folders, including ones under `~/.local/share` that hold no docket data, and plain reads (`ls`, `cp` *from* the data root). Tracked `tickets/` files are recoverable from Git and stay out of scope.
## How to check
The allowed cases above are refused after the change. `mv /tmp/a /tmp/b` and `mv ~/.local/share/other /tmp/x` still pass. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small, and it only tightens. Moving a parent like `~/.local/share` or `.git` becomes refused, which is the intent. It changes `docket-owner.py`, the same file as dot-slp (building now) and dot-1kz (held): start after dot-slp merges.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
