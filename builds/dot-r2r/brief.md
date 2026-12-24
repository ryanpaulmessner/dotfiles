# Brief: dot-r2r

## This build
- Ticket: dot-r2r
- Coordinator: Herdr terminal t5cb
- Worktree: ~/dev/dotfiles-worktrees/dot-r2r-instruction-guard on fix/dot-r2r-instruction-guard
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dot-r2r-instruction-guard
- Base: 9777c83e12b7633e20a90467b6f7365c04f0be24
- Report: ~/dev/dotfiles/builds/dot-r2r/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The shell guard refuses writing an owner instruction note (`[instruction <id> …]`), directly or through `instruct.py`, from any session other than owner chat or the repo coordinator of that checkout. Every other note and command keeps working.


## Read first
- `AGENTS.md` in the repo root ("Claude shell hook", "Checks").
- The ticket: `docket show dot-r2r`. The skills side: `tickets/sk-xr6.79.md` in `~/dev/utils/skills` (read only).
- `agents/claude-hooks/role_commands.py`: `coordinator_command`, `current(cwd)`, the role check, and `check_build_kill` (from dot-t1g) as the pattern for a check that applies across roles.
- `agents/claude-hooks/coordinator.py` (`identity`, roles, scope, main checkout matching).
- `agents/claude-hooks/docket-owner.py`, only for how docket command words and flags are parsed.
- `~/dev/utils/skills/skills/dispatch/scripts/instruct.py` (read only): the note text it writes (`[instruction {key}{suffix}] …`, `[instruction {id} {status}] …`) and its subcommands `new`, `outcome`, `stop`. It is invoked as `python3 "$D/instruct.py" …` with `D` under `~/dev/utils/skills/skills/dispatch/scripts` or `~/.claude/skills/dispatch/scripts`.
- `agents/claude-hooks/test_roles.py` for the stub pattern.


## Tickets
dot-r2r

## Skills
Use `tdd` at the hook's public seam: the real hook fed inert command text, with stubbed `hc` answers, through `test_roles.py`. Red first, one case at a time:
1. A build (`ticket=demo-1`, no role): `docket note demo-1 '[instruction abc123def456] resume'` is refused with "Instruction notes come only from owner chat or the repo coordinator. Report to the coordinator instead."
2. Same build: `docket update demo-1 --body '…[instruction abc123def456 done] x…'` is refused.
3. Same build: `python3 ~/.claude/skills/dispatch/scripts/instruct.py outcome demo-1 abc seen --evidence x` is refused.
4. Owner chat (`instruct.py new`, `docket note … '[instruction …'`) and the repo coordinator (`instruct.py outcome` and `stop`, `docket note … '[instruction …'`) pass.
5. A build's ordinary `docket note demo-1 'gate passed'` passes.
6. Unknown identity gets the existing "Herdr identity unknown… retry the command." message.
7. A scoped coordinator, or a coordinator whose main checkout differs from the cwd's checkout, is refused.
Then run `task ci:hooks`, which also runs skills' pi house-guard suite against this checkout, to confirm pi enforces the same rule. If pi needs a change in skills to enforce it, stop and report that instead of editing skills.


## Decisions already made
- Match the literal substring `[instruction ` in the note or body text, after the shell walk resolves quoting. Quoted text in other commands (for example `hc send` or `git commit -m`) is not a note and stays allowed.
- Allowed roles: `owner-chat`, and `coordinator` with no `scope` label whose main checkout is the cwd's checkout. Everything else is refused, including scratch and issue-chat terminals and unlabelled sessions with `HC_TERMINAL_ID` set. With `HC_TERMINAL_ID` unset, keep the existing rule in `coordinator.py` for a configured main checkout.
- The guard fails closed: if identity can't be read, refuse with the retry message.
- Don't change `instruct.py`, Foreman or docket.


## Scope and boundaries
Allowed: `agents/claude-hooks/role_commands.py`, `coordinator.py` only if a helper is needed, `docket-owner.py` only for shared parsing, `test_roles.py` (or a new test file beside it that `ci:hooks` discovers), and the "Claude shell hook" paragraph of `AGENTS.md`. Off-limits: `agents/claude-hooks.json`, `~/.claude/settings.json`, the skills, foreman and docket checkouts, other guard scripts. No sibling builds are running in this repo.


## Browser checks
None


## Design
None: nothing a user sees changes


## Done when
- The seven cases pass in the tests.
- The report says whether pi's house-guard enforced the same cases through `ci:hooks`, naming the test or output that shows it.
- Gates, in order: `task ci:run`, then `task ci:hooks`. Both pass. A `ci:hooks` skip line for node or the skills checkout is not a pass: report it.
- Small: yes.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-r2r --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-worktrees/dot-r2r-instruction-guard. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
