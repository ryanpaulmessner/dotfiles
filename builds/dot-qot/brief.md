# Brief: dot-qot

## This build
- Ticket: dot-qot
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-no-squash on fix/dot-qot-no-squash
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-no-squash
- Base: c2d4a0a4123157e900cd0e3e22adf50d9ed531db
- Report: ~/dev/dotfiles/builds/dot-qot/report.md
- Test-session model: anthropic/claude-haiku-5-5

## Goal
The merge guard refuses `gh pr merge` that would squash or rebase, so every merge keeps its commits and the approved head. Plain merges with a matching pin behave as before.


## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (merge approval paragraphs).
- Ticket dot-qot: `docket show dot-qot` in the main checkout.
- `agents/claude-hooks/merge-approval.py` flag loop (around lines 95-125): `--auto` refusal is the pattern; the regex `(-[dmrs]+|--(admin|delete-branch|disable-auto|merge|rebase|squash))(=(true|false))?` currently accepts squash and rebase.
- `agents/claude-hooks/test_merge_approval.py`.
- Skills' `pi/house-guard/test.ts` (read only, `~/dev/utils/skills/pi/house-guard/test.ts`): lines ~558 and ~601 use `--squash` and `-sd` as examples of allowed merges. `task ci:hooks` runs that test against this checkout's hooks, so it will go red after your change.


## Tickets
dot-qot

## Skills
`tdd` at the hook's command-line seam, red first:
1. Refused, with a message naming the flag and saying to use `--merge`, before any approval lookup: `--squash`, `--rebase`, `-s`, `-r`, combined short flags containing s or r (`-sd`, `-dr`, `-ms`), and `=true`/`=false` spellings of the long flags.
2. Still allowed with a matching pin: `--merge`, `-m`, `-md`, `-d`, `--delete-branch`, `--admin` as today.


## Decisions already made
- Refuse every squash or rebase spelling, including `--squash=false`. Simpler than reasoning about false values.
- Only the flag handling changes. Accepted reasons, pin rules and every other guard stay as they are.


## Scope and boundaries
- Allowed: `agents/claude-hooks/merge-approval.py`, `agents/claude-hooks/test_merge_approval.py`, and AGENTS.md's merge paragraph if it describes accepted flags.
- Off limits: the skills repo (do not edit `test.ts`), docket, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`.
- Skills test: the coordinator is asking the skills coordinator to change test.ts's examples to `--merge`. If `ci:hooks` fails only in the house-guard test on the squash examples, record the exact failing lines in the report and send the question; don't work around it.
- No sibling builds in this file now. dot-hfs and dot-i65 (same file) come later.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seam 1 tests failed before the change; seam 2 tests pass before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test, see Scope)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-qot --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-no-squash. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
