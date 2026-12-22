---
id: dot-3mx
title: "Name git in the shell guard's refusal when git times out"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: ["dot-zxb"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 124: docket-owner exits 6 on a git timeout and the shell guard names git in its refusal."
stage: "end"
---

## For you
When the guard refuses a shell command because git didn't answer in time, the message says so, instead of the generic "Owner action or unclear target".
## Why now
dot-zxb (2026-12-19) made the owner guard (`docket-owner.py`) refuse a git timeout within 2 seconds with a message naming git. The Claude file tools show that message. But `agents/claude-hooks/block-dangerous-shell.sh` discards docket-owner's stderr and maps its exit statuses to fixed text, so a shell command such as `touch questions/a` still shows the generic refusal.
## Touches
`docket-owner.py` `main()` returns a dedicated exit status for `GitTimeout`, and `block-dangerous-shell.sh` maps that status to the git message. Tests at the hook's command-line seam with a hung stand-in `git`.
## Leaves alone
What is allowed or refused. Every other exit status and message.
## How to check
With a hung stand-in git, `touch questions/a` in a configured repo is refused with the git message, within about 2 s. All other guard tests are unchanged. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small, message only. It uses the same file as dot-slp (`docket-owner.py`), so the two shouldn't run at the same time.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
