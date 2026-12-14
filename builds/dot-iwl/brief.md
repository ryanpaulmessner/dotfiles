# Brief: dot-iwl — Lint hook: chained commit commands

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-lintmsg on fix/dot-iwl-lint-hook-chained-commits. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-iwl question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-iwl/report.md, not inside this worktree. Then run `hc send t1 "[dot-iwl report] /home/rpmessner/dev/dotfiles/builds/dot-iwl/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: d6621e1d6735e64e69f01bf257ba000c1d02192d (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: dotfiles is public and live. The hooks under agents/claude-hooks are linked into the owner's Claude configuration from the MAIN checkout; your worktree copy is not live. Gate: `task ci:run`. Conventional commits. One commit per shell command (the live hook refuses more). Never put a user name, host name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`.

## Goal
An ordinary shell line holding several `git add` and `git commit` steps is not refused by the lint-configuration hook when nothing protected is involved, and when a multi-commit line must be refused the message says why in plain words. Read `docket show dot-iwl` (ticket file is in this worktree, uncommitted: commit it first).

## Evidence
First real use, 2026-12-13, in a docket worktree with no protected change: `git add a && git commit -m one && git add b && git commit -m two` exits 2 with 'Cannot verify docket lint approval. Check the index and configuration.' Each pair alone exits 0. Reproduce this through block-sensitive-commit.sh in a scratch clone named docket before changing anything.

## Read first
agents/claude-hooks/lint-approval.py and test_lint_approval.py; builds/dot-v8o/report.md and report-r2.md (the rule, the commit forms it refuses and why); AGENTS.md hook notes.

## Decisions already made
- The safe case: if every protected path and every Cargo.toml is identical in HEAD, the index and the working folder (the existing raw-byte comparison, including untracked protected paths), then no sequence of add and commit steps in the line can commit a protected change, so allow the line however many commits it holds. Keep every other refusal (interactive forms, Git overrides, uncertain mutations other than add and commit such as checkout, restore, apply, stash, mv, rm, reset in the same line).
- Otherwise refuse, and the first line says what happened: more than one commit in a command while docket lint configuration differs; run one commit per command. Keep 'Cannot verify' wording only for real faults (unreadable index, malformed TOML, missing docket).
- Do not weaken the staged-tree check for single commits. No change to the approval rule or fingerprint.
- Tests through the real hook entry point for: the reported line passing; the same line refused with the new message when a protected file differs in the working folder; three commits; a line mixing add and commit with one other mutation still refused.

## Skills
diagnosing-bugs (reproduce first); tdd; verify-before-claiming; code-review against the base: Standards, Spec, Risk (do not open a bypass).

## Done when
Ticket acceptance holds; all hook suites pass; `task ci:run` passes.

## Report back
What changed, the reproduction before and after, the forms still refused, commit SHAs, gate tail. Then send the path.
