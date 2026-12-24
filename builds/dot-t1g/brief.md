# Brief: dot-t1g

## This build
- Ticket: dot-t1g
- Coordinator: Herdr terminal t5cb
- Worktree: ~/dev/dot-t1g-kill-guard on fix/dot-t1g-kill-guard
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dot-t1g-kill-guard
- Base: 7d3c177b231a74d607c73623246663413f0db64f
- Report: ~/dev/dotfiles/builds/dot-t1g/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A coordinator can't stop a build terminal with `hc kill` before that build has reported for its current round. The guard refuses, saying: "This build has not reported yet. Wait for its [<ticket> report] message, or stop it deliberately with a reason in loop_record.py event." Terminals without a ticket label, and builds that have reported, can still be killed.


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
