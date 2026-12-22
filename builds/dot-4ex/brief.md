# Brief: dot-4ex

## This build
- Ticket: dot-4ex
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-stalled-grants on fix/dot-4ex-stalled-grants
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-stalled-grants
- Base: b2592cd4b7f5fdfec511d8d92255bcc7ba84d742
- Report: ~/dev/dotfiles/builds/dot-4ex/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The coordinator Stop hook stops calling a ticket stalled while it holds an unexpired slot grant in `docket capacity --json` `granted`, the same as it already does for `waiting`. Everything else it reports stays.


## Read first
- `AGENTS.md` (this repo): "Claude Stop hook" (the stalled-go bullets).
- Ticket dot-4ex: `docket show dot-4ex` in the main checkout, including its notes.
- `agents/claude-hooks/stalled-go.py` `not_queued` (around line 85) and `agents/claude-hooks/test_stalled_go.py` `test_waiting_for_slot_is_accounted` (around line 267) for the stub shape.
- Docket's granted entry shape: `{"ticket":"dot-92g","project":"dot","job":"new","slot":"guaranteed","at":"2026-12-20T01:51:34Z","expires":"2026-12-20T02:01:34Z"}`.


## Tickets
dot-4ex

## Skills
`tdd` at the hook's command-line seam, red first:
1. A stalled ticket with an unexpired `granted` entry (ticket, job, slot, at, expires in the future) → not reported.
2. Still reported: an expired grant; a grant whose `expires` is missing or unparseable.
3. Unchanged: a `waiting` entry is accounted for; an unreadable capacity answer keeps every ticket; capacity is read only when stalled tickets exist.


## Decisions already made
- A grant whose expiry is missing or unparseable doesn't count (the ticket stays stalled): a false reminder is cheaper than a hidden stall.
- Compare `expires` with the current UTC time. A missing `granted` key is the same as an empty list.
- Add "or `granted` with an unexpired slot" to AGENTS.md's stalled-go bullet about `waiting`.


## Scope and boundaries
- Allowed: `agents/claude-hooks/stalled-go.py`, `agents/claude-hooks/test_stalled_go.py`, `AGENTS.md`.
- Off limits: skills, docket, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`.
- No sibling builds running in this repo.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seam 1 and 2 tests failed before the change; seam 3 passes before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-4ex --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-stalled-grants. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
