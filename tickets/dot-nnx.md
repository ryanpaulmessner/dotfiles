---
id: dot-nnx
title: "Codex hooks task reports a dead app server instead of a broken pipe"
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
close_reason: "Merged in PR 131: codex-hooks.py treats BrokenPipeError on send as the app server exiting; test_broken_app_server_fails passed 60/60 (was ~1 in 15 failing)."
stage: "end"
---

## For you
`task codex:hooks` and its doctor check always say the Codex app server exited when it dies at start, instead of sometimes failing with a bare "Broken pipe". The flaky test that has been failing commits about one time in fifteen stops failing.
## Why now
`scripts/test_codex_hooks.py` `test_broken_app_server_fails` (dot-jip, PR 127) failed dot-qlz's publish on 2026-12-19 with `'app-server exited' not found in '…/.codex/hooks.json: [Errno 32] Broken pipe'`. Run 15 times on master it failed once. The fake `codex` exits at once, and writing the first request to its closed stdin raises BrokenPipeError before the script reads its exit.
## Touches
`scripts/codex-hooks.py`: treat BrokenPipeError on writing to the app server like the server exiting, with the same `app-server exited` message. Make the test deterministic.
## Leaves alone
Everything else in the task and doctor check.
## How to check
`test_broken_app_server_fails` passes 50 runs in a row. `task ci:run` passes.
## Risk or cost
Tiny. Every commit in dotfiles runs this test, so the flake blocks commits until it's fixed.
## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
