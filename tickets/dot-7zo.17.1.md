---
id: dot-7zo.17.1
title: "Move the wow-addons workspace tickets onto docket"
type: chore
status: closed
priority: 2
parent: dot-7zo.17
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-21
close_reason: "Owner accepted dot-q-348fbfb6a79bb08a on 2026-12-21. The wow-addons workspace is on docket: docket repo status there is Added and docket check is valid. ui-o-matic stays on foreman by the owner 2026-12-17 decision."
---

## For you
The wow-addons workspace's tickets show up in the docket window like dotfiles does, once you click Add on its repo request there.
## Why now
You confirmed on 2026-12-17 (dot-q-97694c3a4ca08d8b) that only the workspace moves; ui-o-matic never does and foreman stays as an archive.
## Touches
In ~/dev/games/wow-addons (main checkout, no remote): a new docket.toml adopting the existing `wa` ticket IDs, the tracked pre-commit hook `.foreman/hooks/pre-commit` switched from `foreman check` to `docket check`, and the Tickets section of AGENTS.md naming docket. One local commit on main, as in we_go_next_dev's move (ddf3621), then `docket repo request`.
## Leaves alone
Ticket contents and history, the addon repos under the workspace (ui-o-matic, we_go_next_dev and the rest are separate repos), the uncommitted owner edits already in the workspace's AGENTS.md (left unstaged), untracked folders, foreman's code, and your docket config.
## How to check
In ~/dev/games/wow-addons, `docket check` returns valid and `docket repo status` shows Requested. After you click Add in the docket window, pick wow-addons and see its 4 open tickets on the Board.
## Risk or cost
Small. A wrong docs layout fails `docket check`; that is fixed in docket.toml before committing. The commit is local only and can be reverted.
## Visual change
No

## Notes
- 2026-12-17 user: Coordinator t2j8 does this in the workspace main checkout itself: tickets skill says onboarding runs in the target repo main checkout, not a build worktree.
- 2026-12-17 user: Done in ~/dev/games/wow-addons: docket init --adopt (prefix wa), docket check valid (warnings only on the workspace tickets own bodies and wa-tlg.3 claimed with nothing running), pre-commit hook now exec docket check, AGENTS.md Tickets section names docket. Local commit 3af0f8b on main; owner uncommitted AGENTS.md edits left unstaged. docket repo request -> status Requested.
- 2026-12-17 owner: Backlog
