---
id: dot-n2g
title: "Run the dispatch recheck watcher as a user service on both machines"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Desktop done and verified: PR 107 (3407c99) added the service, PR 108 (d88640e) gave the unit its own PATH after the live check found every docket call failing on a stale mise shim. Owner reinstalled; the running process PATH starts with ~/.cargo/bin, no errors since, and its first pass wrote a state lock per live-coordinator repo (dotfiles, docket, skills). Mac half handed to the work Mac skills and dotfiles coordinators by owner pick (dot-q-9f23e8d6481bf8f3, step dot-s-b48cda6bc0861107): the Mac forks lack recheck.py and upstream. Known: recheck.py is SIGKILLed on stop under Omarchy 2s timeout, reported to skills."
---

## For you
Coordinators wake up on their own when something they are waiting on clears: a model usage limit resets, a hold ends or you answer a question. You no longer need to nudge them.
## Why now
The skills repo is building the watcher script (sk-z5v, dispatch `recheck.py --all --watch`). The skills coordinator asked on 2026-12-18 for dotfiles to run it as a user service on both machines. Today a build waiting on a usage limit or a hold sits until someone looks.
## Touches
- A tracked systemd user unit `dispatch-recheck.service`: Type=simple, Restart=on-failure, `ExecStart=/usr/bin/python3 -I %h/.agents/skills/dispatch/scripts/recheck.py --all --watch --interval 900`, WantedBy=default.target.
- A tracked launchd agent for macOS with the same command, KeepAlive and RunAtLoad, and the Mac's Python 3.14 (the same lookup `hook-python.sh` uses). It must not contain the user name or home path.
- A Task task (next to the routine-backup install in `taskfiles/dotfiles.yml`, with a darwin branch) that installs and enables whichever one fits the platform, and refuses with a clear message if `recheck.py` is not installed yet.
- A `task doctor` check that the service is installed and running.
- A README or AGENTS.md line for the new task.
## Leaves alone
The watcher script itself (skills sk-z5v), docket, Herdr, and the routine-backup units. A build writes files and tests only: it never installs, enables or starts the live service. `task install` and `task sync` do not enable it until you approve that separately.
## How to check
After sk-z5v merges and this merges, run the new task on each machine. On Omarchy, `systemctl --user status dispatch-recheck.service` shows it active. On the Mac, `launchctl list` shows the agent with a PID. `task doctor` passes on both. Stopping the script by hand makes systemd and launchd restart it.
## Risk or cost
Small. A crashing script restarts every few seconds; Restart=on-failure and launchd's throttle limit that. Waking every 15 minutes costs a few reads.
## Visual change
No

## Details
Requested by the skills coordinator (t2j7) on 2026-12-18. Enable only after sk-z5v's pull request merges, because the script lands there. Not expressible as a cross-repo dependency: check sk-z5v in the skills repo before starting.

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-18 user: Merged in PR 107 (3407c99); the service runs only after the owner enables it on each machine.
- 2026-12-18 user: PATH fix merged in PR 108 (d88640e); the installed unit still has the old PATH until the enable task reruns.
