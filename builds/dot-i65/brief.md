# Brief: dot-i65

## This build
- Ticket: dot-i65
- Coordinator: Herdr terminal t2j8
- Worktree: ~/dev/dotfiles-approval-carried on fix/dot-i65-approval-carried
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-approval-carried
- Base: c2d4a0a4123157e900cd0e3e22adf50d9ed531db
- Report: ~/dev/dotfiles/builds/dot-i65/report.md
- Test-session model: anthropic/claude-opus-5-5

## Goal
The merge guard accepts docket's `approval_carried` answer under the same head pin, so a PR whose only commits since the owner's Approve are clean merges of the base branch can merge without a fresh Approve. Every other answer is judged as today.


## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (merge approval paragraphs).
- Ticket dot-i65: `docket show dot-i65` in the main checkout.
- `agents/claude-hooks/merge-approval.py`: how it reads `docket pull show URL --json` and accepts `owner_approved` and `records_only` (dot-27u added records_only; follow its shape).
- `agents/claude-hooks/test_merge_approval.py`.
- Docket's answer shape (docket-p9m.8, merged as docket PR 420; the docket coordinator's summary):
  - `reason: "approval_carried"`, `approved: true`, plus key `approved_head`: 40-hex, the head the owner approved. It is present only with this reason.
  - `head` is the PR's current head. `approved_at` is the original approval's time. `version` stays 1.
  - Every other answer keeps its exact six keys (version, pull, head, approved, approved_at, reason).
  - Exit 0. Text form: `Approved by owner for A, carried to H: every commit since is a clean merge of the base branch`.
  - Verify against `docket pull show --help` or docket's source in `~/dev/utils/docket` (read only).


## Tickets
dot-i65

## Skills
`tdd` at the hook's command-line seam, red first:
1. Allowed: `approval_carried` with `approved: true`, a 40-hex `approved_head`, and `head` equal to the `--match-head-commit` pin.
2. Refused:
   - `approval_carried` with `approved: false`, a missing or malformed `approved_head`, or `head` not equal to the pin;
   - `approved_head` present with any other reason;
   - an unknown reason.
3. Unchanged: `owner_approved` and `records_only` behave exactly as before.


## Decisions already made
- The pin is compared with `head`, the current head; `approved_head` only has to be well-formed. Docket has already checked that the commits between them are clean merges.
- Only the accepted-reason logic changes. Head pinning, `--auto`, shell-string checks and every other guard stay as they are.


## Scope and boundaries
- Allowed: `agents/claude-hooks/merge-approval.py`, `agents/claude-hooks/test_merge_approval.py`, and AGENTS.md and agents/dev-root/AGENTS.md where they list the accepted reasons (one sentence, like dot-27u's records_only sentence).
- Off limits: the skills repo, docket, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`.
- Sibling running in the same file: dot-qot (terminal t30s, refusing --squash/--rebase in the flag loop). Stay out of the flag loop; the coordinator merges any overlap at publish.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seam 1 and 2 tests failed before the change where they should; seam 3 passes before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-i65 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-approval-carried. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
