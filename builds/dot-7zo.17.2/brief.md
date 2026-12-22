# Brief: dot-7zo.17.2

## This build
- Ticket: dot-7zo.17.2
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-foreman-rule on docs/dot-7zo.17.2-foreman-rule
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-foreman-rule
- Base: c2d4a0a4123157e900cd0e3e22adf50d9ed531db
- Report: ~/dev/dotfiles/builds/dot-7zo.17.2/report.md
- Test-session model: anthropic/claude-haiku-5-5

## Goal
The shared ~/dev instructions and this repo's AGENTS.md say that the first work in any repo still on foreman tickets is moving it to docket, before anything else. ui-o-matic's line reflects its move to docket.


## Read first
- Ticket dot-7zo.17.2 and its epic dot-7zo.17: `docket show dot-7zo.17.2` in the main checkout.
- `agents/dev-root/AGENTS.md` (linked live as ~/dev/AGENTS.md): line 33 ("Other repos with `tickets/` keep foreman's ticket verbs until cutover") and line 62 (ui-o-matic issue tracking).
- This repo's `AGENTS.md`, Tickets section (around line 226): the same sentence.
- The `writing-for-agents` skill (terse; brevity filter: medium).


## Tickets
dot-7zo.17.2

## Skills
No code. Check by reading:
1. `rg -n foreman AGENTS.md agents/dev-root/AGENTS.md` shows only the migrate-first rule, ui-o-matic's status and the existing retired-`coord` line.
2. Whether ui-o-matic has already moved: look for `~/dev/games/wow-addons/ui-o-matic/.docket` or its docket config (read only). If it has, line 62 says docket. Otherwise it says its tickets are moving to docket.


## Decisions already made
- Rule wording, in the owner's words: the first work in any repo still on foreman tickets is migrating it to docket, before anything else. Keep the pointer to the `tickets` skill for the commands.
- dotfiles installs no foreman binary; nothing to remove.


## Scope and boundaries
- Allowed: `agents/dev-root/AGENTS.md`, `AGENTS.md`.
- Off limits: the tickets skill and other skills files, other repos, the foreman binary, `task dot:symlink`/`install`/`sync`.
- Sibling builds in this repo: dot-qot (publishing) and dot-i65 (queued) change `AGENTS.md`'s merge paragraph only. Don't touch that paragraph.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Both checks above hold.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-7zo.17.2 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-foreman-rule. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
