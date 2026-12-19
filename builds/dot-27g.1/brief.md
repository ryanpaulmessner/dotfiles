# Brief: dot-27g.1

## This build
- Ticket: dot-27g.1
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-blocked-answer on fix/dot-27g.1-blocked-answer
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-blocked-answer
- Base: f1143e9220c99be668d7e0bbcb051704f85440f4
- Report: ~/dev/dotfiles/builds/dot-27g.1/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When docket answers that a pull is blocked by open tickets, the merge guard's refusal names the blockers to close, instead of telling the agent to check its docket install. Nothing newly allowed.


## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (merge approval paragraphs).
- Ticket dot-27g.1: `docket show dot-27g.1` in the main checkout.
- `agents/claude-hooks/merge-approval.py` `require_approval` (dot-i65 just added `approval_carried`; follow its shape) and `test_merge_approval.py`.
- Docket's answer (docket-p9m.10, docket PR 422):
  - `reason: "blocked"`, `approved: false`, `approved_at: null`, plus `blockers`: an array of open blocker IDs, local or foreign. `blockers` is present only with that reason.
  - `version` 1, exit 0.
  - An unreadable foreign blocker gives `unavailable` (exit 1).
  - Verify against `docket pull show --help` (it lists every reason now) or `~/dev/utils/docket` source, read only.


## Tickets
dot-27g.1

## Skills
`tdd` at the hook's command-line seam, red first:
1. A blocked answer (`approved: false`, `approved_at: null`, `blockers: ["a-1", "b-2"]`) is refused with a message naming `a-1, b-2` and saying to close or resolve them, then get a fresh pin.
2. Refused as unexpected:
   - a blocked answer with `approved: true`, a non-null `approved_at`, or malformed `blockers` (not a list, empty, or holding non-strings);
   - `blockers` alongside any other reason.
3. Unchanged: `owner_approved`, `records_only` and `approval_carried` answers, and exit 1 keeps today's "could not read" refusal.


## Decisions already made
- Refusal wording only. Accepted reasons, head pinning and flag handling stay as they are.


## Scope and boundaries
- Allowed: `agents/claude-hooks/merge-approval.py`, `agents/claude-hooks/test_merge_approval.py`.
- Off limits: docket, skills, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`.
- Sibling running: dot-27g.2 (terminal t325) in `docket-owner.py`; no overlap.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seam 1 and 2 tests failed before the change; seam 3 passes before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-27g.1 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-blocked-answer. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
