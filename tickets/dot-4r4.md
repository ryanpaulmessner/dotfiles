---
id: dot-4r4
title: "Shell guard refuses read-only python3 -c that names a docket record word"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR 147; read-only inline Python filters allowed"
stage: "end"
---

## For you
Reading docket questions with a `python3 -c` filter is no longer refused. Today a read-only script is blocked with "Owner action or unclear target" just because its text contains a docket record word such as `questions` (e.g. `d.get("questions",[])`).

## How to check
Through `block-dangerous-shell.sh` with cwd the skills checkout: `python3 -c 'd={};d.get("questions",[])'` and skills' two calls (below) are allowed; `python3 -c 'd={};d.get("x",[])'` stays allowed; a `python3 -c` that writes into `questions/` or `steps/` (e.g. `open("questions/q.md","w")`, `Path("steps/x").write_text(...)`) is still refused. `task ci:hooks` passes.

## Visual change
No

## Notes
Reported by skills (t4dx), 2026-12-20; their verbatim calls: /tmp/claude-1000/s/131124438247/scratchpad/hook-repro.md (scratch, may vanish). Call 1: `docket question ls --json | python3 -c '...d.get("questions",[])...'`; call 2: `python3 -c '...json.load(open("<scratch>/questions.json"))...d.get("questions",[])...'`.
Bisected by the coordinator: the trigger is the bare word `questions` in the script source, not the ticket id or `answer`. Path: `docket-owner.py` `outputs()` → `script_destinations()` finds no write target → `mentions_record()` matches `questions` (a `checkout` name from `docket guard paths`) against `cwd/questions`, a checkout record in a docket repo → UnknownDestination. Fix direction: a Python script whose AST proves no write-capable call shouldn't be refused for mentioning a record name in a string; keep refusing when writes exist or the destination is unknown. Check the same for `steps` and data names. Standalone: one-off guard fix, no open epic fits.
- 2026-12-20 docket: Backlog: Created without an approved epic
