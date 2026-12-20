# Brief: dot-hfs

## This build
- Ticket: dot-hfs
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-typed-verdicts on fix/dot-hfs-typed-verdicts
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-typed-verdicts
- Base: 02e42c2c68efe74fd2c37c08605f5713ea379af1
- Report: ~/dev/dotfiles/builds/dot-hfs/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The Claude Code merge guard accepts docket's typed verdicts `type_personal` and `type_prototyping`, with the same checks as `records_only`, so personal and prototyping projects can merge without the owner's Approve. Every other answer it refuses stays refused.


## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (merge approval paragraphs).
- Ticket dot-hfs: `docket show dot-hfs` in the main checkout.
- `agents/claude-hooks/merge-approval.py` `require_approval` (around lines 75–110: records_only, approval_carried, blocked) and `test_merge_approval.py`.
- Docket's answer (docket-bzn, docket PR 423; read only, `~/dev/utils/docket`): `crates/docket-cli/src/skill.txt` lines 134–142 and `crates/docket-cli/src/catalog.rs` line 212. `records_only`, `type_personal` and `type_prototyping` have the same six keys as `owner_approved` (version, pull, head, approved, approved_at, reason) with `approved: true` and `approved_at: null`. Docket decides which pulls qualify; the guard only checks shape and pin. Note: the installed `docket` binary may predate PR 423 (its `pull show --help` doesn't list these reasons yet); test against stub answers, not the live binary.


## Tickets
dot-hfs

## Skills
`tdd` at the hook's command-line seam, red first:
1. `type_personal` and `type_prototyping` with `approved: true`, `approved_at: null`, exact keys and `head` equal to the pin → allowed.
2. Refused: either reason with `approved: false`, a non-null `approved_at`, a wrong head/pin, an extra key (e.g. `approved_head` or `blockers`), or an unknown `type_*` reason (e.g. `type_production`).
3. Unchanged: `owner_approved`, `records_only`, `approval_carried` and `blocked` behave as before.


## Decisions already made
- Treat the two reasons exactly like `records_only` (null `approved_at` required). Change only the accepted-reason handling; head pinning, flag checks, `--auto`, squash/rebase and shell-string refusals stay.
- Skills side: read (don't edit) skills' pi house-guard (`~/dev/utils/skills/pi/house-guard/`) and agy hook to see whether they check merge reasons themselves. Report what you find; the coordinator routes any skills change.
- Update AGENTS.md's merge paragraph (and `agents/dev-root/AGENTS.md` if it lists the accepted reasons) to name the two typed reasons in one clause.


## Scope and boundaries
- Allowed: `agents/claude-hooks/merge-approval.py`, `agents/claude-hooks/test_merge_approval.py`, `AGENTS.md`, `agents/dev-root/AGENTS.md`.
- Off limits: docket, skills, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, `task docket:install`.
- No sibling builds running in this repo.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seam 1 and 2 tests failed (or were missing) before the change; seam 3 passes before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-hfs --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-typed-verdicts. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
