# Brief: dot-80t

## This build
- Ticket: dot-80t
- Coordinator: Herdr terminal t4dv
- Worktree: ~/dev/dot-80t on fix/dot-80t-upstream-ask-guard
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dot-80t
- Base: eb54f94d9bb9aea2a86189741f523a20cb2a775e
- Report: ~/dev/dotfiles/builds/dot-80t/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The shell guard refuses a `docket question new` whose title or ask proposes opening an issue or feature request on Herdr's project. The refusal reads: "Solve it in docket or the skills, or record the gap on the ticket; do not ask the owner to request it upstream." Other questions pass unchanged.



## Read first
- Ticket dot-80t: `docket show dot-80t` in the main checkout (incident, sizing, check/blocks/passes).
- `AGENTS.md` (this repo): "Claude shell hook".
- `agents/claude-hooks/block-dangerous-shell.sh`: the embedded Python walk, especially `step_refusal` / `unsafe_step` (~line 89). dot-frv added that check for `docket step create`; follow the same shape (shfmt word walk, docket/docket-cli program, flag parsing with `--opt value` and `--opt=value`).
- Tests: `agents/claude-hooks/test_dangerous_shell.py` (the step refusal tests around line 137).



## Tickets
dot-80t

## Skills
`tdd` at the hook's command-line seam (`block-dangerous-shell.sh` with a PreToolUse JSON event, as the existing tests do), red first:
1. Refused, with the refusal text above: `docket question new --ticket docket-c9s --kind confirm --title 'Open an issue on Herdr'"'"'s public project asking for an hc option that never starts a server'`, and the same proposal in `--ask` with a neutral title, and in `--title=` form.
2. Allowed: `docket question new --kind design --title 'Offline machine tab: where should the offline icon go?'`; a question that mentions Herdr without proposing an upstream issue or request (for example asking which Herdr key to bind); and a quoted `hc send` or `docket note` message that contains the incident title (message text is data, not a question).
3. Unchanged: every existing test in `test_dangerous_shell.py` and `test_git_limits.py`.



## Decisions already made
- Size the rule to this incident: `docket question new` (and `docket-cli`), title or ask text that proposes opening/filing/requesting an issue, feature or request on Herdr's project (upstream). Not all questions mentioning Herdr, not other upstream projects, not other commands.
- Put it in the existing shell guard, not a new `block-workflow-mistakes.sh`; pi gets it through house-guard, which runs this script.
- Case-insensitive matching; keep the pattern readable as data (a small list/regex near `step_refusal`).
- Add one terse line to `AGENTS.md` "Claude shell hook" naming the refusal.



## Scope and boundaries
- Allowed: `agents/claude-hooks/block-dangerous-shell.sh`, `agents/claude-hooks/test_dangerous_shell.py`, one line in `AGENTS.md`.
- Off limits: skills, docket, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`. Do not file docket questions to test it; the hook inspects fixture commands only.
- No sibling builds running in this repo.



## Browser checks
None



## Design
None: nothing a user sees changes.



## Done when
- Seam 1 tests failed before the change; seams 2 and 3 pass before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates: `(cd ~/dev/dotfiles && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-80t --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-80t --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dot-80t. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
