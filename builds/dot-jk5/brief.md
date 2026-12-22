# Brief: dot-jk5

## This build
- Ticket: dot-jk5
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-owner-commands on fix/dot-jk5-owner-commands
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-owner-commands
- Base: 90c83c87961aa843b44fd1af178fb8527a7e217e
- Report: ~/dev/dotfiles/builds/dot-jk5/report.md
- Test-session model: anthropic/claude-haiku-5-5

## Goal
The guard's built-in fallback (MINIMUM owner_commands) refuses every owner-only command docket's live `guard paths` answer lists, so refusals don't depend on that query succeeding.


## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (owner records, `guard paths`, MINIMUM fallback).
- Ticket dot-jk5: `docket show dot-jk5` in the main checkout.
- `builds/dot-j59/report.md` seam 2 table in the main checkout (the 12 missing commands).
- `agents/claude-hooks/docket-owner.py`: MINIMUM and how owner_commands are matched (prefix of words after `docket`, non-owner forms).
- `docket guard paths --json` (read only) and `docket <command> --help` for each of the 12, to see which forms are owner-only.


## Tickets
dot-jk5

## Skills
`tdd` at the hook's command-line seam (`docket-owner.py` run alone, as `test_docket_owner.py`'s `owner()` helper does), red first:
1. With `guard paths` failing (fallback), each of the 12 commands is refused: check, go, park, pull unpair, question answer, question reopen, remote act, repo add, step cannot-do, step done, triage, unpark.
2. Forms coordinators and builds run stay allowed on fallback, as they are with the live answer, e.g. plain `docket check`. If docket's live answer gates only some forms of a command, mirror that split. If you can't tell from docket's help and guard paths, stop and send the question.


## Decisions already made
- Only MINIMUM's owner_commands changes (plus any matching needed to mirror docket's own owner/non-owner split). Nothing else in the guard.


## Scope and boundaries
- Allowed: `agents/claude-hooks/docket-owner.py` and `agents/claude-hooks/test_docket_owner.py`.
- Off limits: the docket repo, live `~/.claude/settings.json`, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, the skills repo.
- No sibling builds running.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seam 1 and 2 tests exist; seam 1 failed before the change.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-jk5 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-owner-commands. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
