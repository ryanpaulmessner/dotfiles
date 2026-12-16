---
id: dot-frv
title: "Refuse long or chained commands in steps for another machine"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "Merged as pull request 92 (257f29c) at the owner-approved head. Live guard refuses a piped --run with --machine and allows the same text quoted in a note; 155 hook tests and task ci:run pass on a fresh checkout of master."
---

## For you
When an agent writes you a step for another machine, the command it asks you to type there is one short line. A long or chained command is refused before the step reaches you, because you cannot paste between machines.

## Why now
You answered steps for another machine "cannot do": skills step sk-s-f44fd557af46aca6 asked you to type a 230-character chained line on the work Mac. Skills ticket sk-7gq changes the wording in the tickets skill, but wording alone did not stop this before, so the skills coordinator asked for an enforced check here.

## Touches
The Claude Code shell guard in `agents/claude-hooks` (the skills report names a script, `block-workflow-mistakes.sh`, that does not exist in this repo; put the check in the existing shell guard unless the build finds a reason for a new registered script). For `docket step create` or `ask.py step` with a machine flag, read every run value (both flag forms, any order) and refuse one longer than 60 characters or containing `&&`, `|` or `;`. Refusal text: "Use one short tracked command on that machine, or ticket it first." Tests with both fixtures from the skills report, plus a 150-character plain command and short chains to isolate each condition. A line in `AGENTS.md`.

## Leaves alone
Steps without a machine flag. The tickets skill text (skills sk-7gq). pi's guard, unless the shell guard is already shared with it. Docket itself.

## How to check
Hook tests: the verbatim chained command from sk-s-f44fd557af46aca6 with the work Mac flag is refused with the message; `docket step create 'Apply links' --machine work_mac --action 'Apply links from the checkout' --run 'python3 scripts/link.py --apply' --expect 'Links applied' --then 'Check launcher'` passes; the same long command without a machine flag passes. Then the same two through the live guard after merge. Fixtures: `builds/sk-7gq/report.md` in the skills checkout.

## Risk or cost
Low. The machine flag is a stand-in: the guard cannot tell a step for this machine that happens to name it. A legitimate short command containing a pipe is refused and has to become a tracked script first, which is the intent.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
