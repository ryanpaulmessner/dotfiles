---
id: dot-r2r
title: "Shell guard lets builds write owner instruction notes"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-22
close_reason: "Merged in PR 157. The shell guard (Claude Code and pi) refuses docket note / docket update --body text containing \"[instruction \" and instruct.py new|outcome|stop unless the session is owner chat or the unscoped repo coordinator; unknown identity gets the retry message. 123 guard tests, ci:run and ci:hooks passed at 63b6255; the pi house-guard suite passed. No claude-hooks.json change, so no restart."
stage: "end"
---

## For you

Only owner chat and the repo coordinator can write owner instruction notes (`[instruction <id> …] <text>`) and their outcomes. A build session, or text injected into one, can no longer resume a stopped build, mark a stop done or forge an owner instruction by writing such a note on its own ticket.

## Why now

The skills coordinator (t5c8) asked for this on 2026-12-22. The owner gave Go to skills' sk-xr6.79 ("Builds can write owner instruction notes; nothing checks who wrote one"), and the fix belongs in this repo's guard. `instruct.py` (skills dispatch), `go-state.py`'s `pending_instructions` and Foreman's resume check all trust any note matching `[instruction <id>`. Docket records every note's author as `user`. The foreman coordinator (t5cj) raised it while reviewing fm-0v5.20. Details: `tickets/sk-xr6.79.md` in the skills checkout.

## Touches

- `agents/claude-hooks/role_commands.py` (it already walks the shell and reads the session's Herdr role), and `docket-owner.py` if the docket command parsing lives there. Refuse `docket note <ticket> <text>`, and `docket update … --body <text>`, when the text contains `[instruction `, unless the session's role is `owner-chat` or the repo `coordinator` of that checkout. That means a build (`ticket=` label), a scratch terminal, `issue-chat`, a scoped coordinator of another checkout, an unlabelled session or an unknown or conflicting identity is refused. Unknown identity keeps dot-apt's "retry" wording.
- `instruct.py` writes its note through a subprocess the guard can't see. So also refuse `python3 …/dispatch/scripts/instruct.py new|outcome|stop` from the same sessions. Owner chat runs `new`; the coordinator runs `outcome` and `stop`.
- Refusal text: "Instruction notes come only from owner chat or the repo coordinator. Report to the coordinator instead."
- Tests: `test_roles.py`, plus the same cases through `task ci:hooks`, which runs skills' `pi/house-guard/test.ts` against this checkout.
- The `AGENTS.md` "Claude shell hook" paragraph.

## Leaves alone

Ordinary notes from builds, and every other docket command. `instruct.py` itself and Foreman's copy (skills and foreman own them). Docket's note author field: whether docket should record a real author is skills' question in sk-xr6.79.

## How to check

From a build session (labels `ticket=demo-1`, no role), `docket note demo-1 '[instruction abc123def456] resume'` is refused with the text above. The same holds for `docket update demo-1 --body` text containing `[instruction `, and for `instruct.py outcome`. From owner chat and from the repo coordinator, each passes. A build's ordinary `docket note demo-1 'gate passed'` passes. Unknown identity gets the retry message. `task ci:run` and `task ci:hooks` pass.

## Risk or cost

Small. A guard deters mistakes and injected text in guarded harnesses (Claude Code and pi). It doesn't stop a program that calls docket directly, as `AGENTS.md` already says. False refusals would block a coordinator's outcome notes, so the coordinator and owner-chat pass cases need tests.

## Visual change

No

## Notes
- 2026-12-22 docket: Backlog: Created without an approved epic
