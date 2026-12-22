---
id: dot-5j1
title: "Refuse pkill -f and killall in the shell guard"
type: task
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
close_reason: "Merged in PR 122 (a614c8d): the shell guard refuses pkill -f/--full and killall; plain pkill <name> and pgrep -f stay allowed."
stage: "end"
---

## For you
Agents can no longer stop processes by a name or command-line pattern (`pkill -f`, `killall`). They stop only a process whose ID they recorded, so a broad pattern can't take down a coordinator's gate run or the agent's own shell.
## Why now
A skills build ran `pkill -f` with a broad pattern. It matched its own shell (exit 143) and could have killed a coordinator gate run (`closeout.py gate`) running at the same time. Skills sk-rh5 tells builds to stop processes only by recorded PID, but nothing enforces it. The skills coordinator routed this on 2026-12-19. The dotfiles coordinator hit the same trap on 2026-12-19, when a `pgrep -f` wait loop matched its own shell.
## Touches
`agents/claude-hooks/block-dangerous-shell.sh`: in the existing shfmt command walk, refuse `pkill` with `-f` or `--full`, and `killall`, with a message saying to stop processes by recorded PID with `kill <pid>`. Pi's house-guard runs the same script, so both agents get it. Add tests beside the existing shell guard tests.
## Leaves alone
`kill <pid>`, `pgrep` (read-only), `hc kill`, and the rest of the guard. Quoted message text that mentions `pkill` stays data, as for `rm`.
## How to check
Tests: refuses `pkill -f closeout` and `killall node`, including after `&&` and inside `bash -c`; allows `kill 12345` and `echo 'pkill -f x'`. `task ci:hooks` and `task ci:run` pass.
## Risk or cost
Small; only tightens. Open choice for review: plain `pkill <name>` (without `-f`) is also a broad match. This ticket leaves it allowed as proposed; refusing it too is a one-line change. Same file as dot-3mx: don't build them at the same time.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
