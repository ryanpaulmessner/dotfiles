# Brief: dot-t1g

## This build
- Ticket: dot-t1g
- Coordinator: Herdr terminal t5cb
- Worktree: ~/dev/dot-t1g-kill-guard on fix/dot-t1g-kill-guard
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dot-t1g-kill-guard
- Base: 7d3c177b231a74d607c73623246663413f0db64f
- Report: ~/dev/dotfiles/builds/dot-t1g/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A coordinator can't stop a build terminal with `hc kill` before that build has reported for its current round. The guard refuses, saying: "This build has not reported yet. Wait for its [<ticket> report] message, or stop it deliberately with a reason in loop_record.py event." Terminals without a ticket label, and builds that have reported, can still be killed.


## This round
Review found one Important issue (full review: ~/dev/dotfiles/builds/dot-t1g/review.md). Dispatch labels gate and scratch terminals `scratch=1` plus `ticket=<id>`. Your own gate terminal t6d2 carried `{"scratch":"1","ticket":"dot-t1g"}`. `check_build_kill` skips only `role=issue-chat`, so it refuses `hc kill` on a hung gate or scratch terminal until the build reports. That breaks the coordinator's `gate_stalled` procedure, which stops a hung gate.

Do now:
1. Red first: add a test in `test_roles.py` showing `hc kill` on a terminal labelled `scratch=1, ticket=demo-1` passes with no report and no stop event.
2. Make it pass by leaving `scratch=1` terminals to the existing policy, as issue chat already is. Keep every other case as it is.
3. In the report, note that machine-qualified addresses always fail closed (the refusal comes before the stop-event check) and that this is intended. Change no code for it.
4. Rerun the same two gates at the new HEAD and record them with `closeout.py gate`.

5. dot-apt has merged into master (d80263d). It changes the same refusal block in `role_commands.py`: for `session.role == 'unknown'` it raises 'Herdr identity unknown: lookup timed out or failed; retry the command.' before the final coordinator-only raise, and adjusts `test_roles.py` and `test_merge_approval.py`. Merge local `master` into your branch (no rebase, no push) and keep both behaviours: unknown identity gets the retry message; owner chat still gets your kill check and coordinator-only. Run the gates after the merge.

Leave alone: everything else in the review passed.

## Read first
- `AGENTS.md` in the repo root (sections "Claude shell hook" and "Checks").
- The ticket: `docket show dot-t1g` (blocks, passes and incident).
- `agents/claude-hooks/role_commands.py`: it already recognizes `hc kill` and reads the target's labels via `hc get` (`target()`).
- `agents/claude-hooks/block-dangerous-shell.sh`, for how the shell guard calls its Python helpers.
- `~/dev/utils/skills/skills/dispatch/scripts/loop_record.py`, for the event lines it writes into `builds/<ticket>/loop.md`.
- `docket doc path --help`: resolve the ticket's main checkout and build folder with `docket doc path report <ticket> --json`, run from the target terminal's cwd, not a guessed path.


## Tickets
dot-t1g

## Skills
Use `tdd` at the guard's public seam, the check `role_commands.py` returns, with stubbed `hc get` and a temporary build folder, in `test_roles.py` (or `test_dangerous_shell.py` if it lands in the shell script). Red first, in this order:
1. Blocks `hc kill t686` when t686 carries `ticket=docket-mrx` and no `report*.md` is newer than the newest `brief*.md`.
2. Passes once `report.md` is newer than the brief.
3. Passes for a terminal with no ticket label.
4. Passes after a deliberate stop. Your choice of form; the ticket suggests a `loop_record.py` event in `loop.md` newer than the newest brief. Say in the report what you chose and why.


## Decisions already made
- The check goes in the existing shell guard path (`block-dangerous-shell.sh` or the helper it calls). No new registered script.
- Scope: a literal `hc kill <address>` on a `ticket=`-labelled terminal. `hc rm`, `closeout.py retire`'s own cleanup and `role=issue-chat` terminals are untouched; an issue chat is not a build.
- If the main checkout or the build folder can't be resolved, refuse with a message naming what couldn't be read (fail closed, like the other guards).


## Scope and boundaries
Allowed: `agents/claude-hooks/role_commands.py` (or a new helper module it imports), `agents/claude-hooks/block-dangerous-shell.sh` only if the call has to go there, their tests, and the "Claude shell hook" section of `AGENTS.md` (one short line on the new refusal). Off-limits: `agents/claude-hooks.json`, `~/.claude/settings.json`, the skills repo (`loop_record.py` is read-only for you), other hook scripts. Sibling build running now: dot-apt (unknown-identity refusal text and the Herdr lookup in `coordinator.py`), which also edits `role_commands.py` and `test_roles.py`. Keep your change to the `hc kill` path so the two merge cleanly. Hook edits go live in `~/.claude/hooks` only after merge.


## Browser checks
None


## Design
None: nothing a user sees changes

## Done when
- All four cases pass in the guard's tests.
- The `AGENTS.md` "Claude shell hook" section names the new refusal in one line.
- Gates, in order: `task ci:run`, then `task ci:hooks`. Both pass. A `ci:hooks` skip line for node or the skills checkout is not a pass: report it.
- Small: yes.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-t1g --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dot-t1g-kill-guard. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
