# Brief: dot-7zo.15 — Push hook: tests for the ticket-id branch rule

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-pushtests on test/dot-7zo.15-branch-ticket-tests. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-7zo.15 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-7zo.15/report.md, not inside this worktree. Then run `hc send t1 "[dot-7zo.15 report] ~/dev/dotfiles/builds/dot-7zo.15/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: a2b2fe65af0d4ff65c44d3083fd0247e5187fe42 (master plus the open hook fix, pull request 29; you are already on the branch in this worktree; the owner's go mark on your ticket is an uncommitted edit in tickets/dot-7zo.15.md: commit it with your first commit). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.

Repo notes that replace anything above that is docket-specific: this is the dotfiles repo, whose files are LIVE (linked into the home directory). Gate: `task ci:run` (also run by the commit-msg hook); commits are conventional (`cog verify`). No scripts/gate.sh, no scratch window, no Rust. Report path: ~/dev/dotfiles/builds/dot-7zo.15/report.md.

## Goal
The rule itself shipped in pull request 27 and is live; what the ticket still lacks is its third acceptance line: tests for each case, and confirmation that pi's house-guard runs the same hook. Read `docket show dot-7zo.15` and AGENTS.md.

## Read first
agents/claude-hooks/branch-ticket.py and how block-dangerous-shell.sh calls it; agents/claude-hooks/test_merge_approval.py and its wiring in taskfiles/ci.yml (added by the base branch: follow that pattern exactly); ~/dev/utils/skills/pi/house-guard/index.ts and test.ts, read only.

## Decisions already made
- Add agents/claude-hooks/test_branch_ticket.py (unittest, scratch repos in temp folders, every subprocess with GIT_* removed from its environment: a guard test that inherits GIT_DIR inside a commit hook re-initialised a real repository today) and run it from `task ci:run` beside the merge approval tests.
- Cases: each acceptance line in the ticket; branch with the repo's prefix id allowed; without it refused with the expected form in the message; another repo's prefix refused; pr-assets exempt; repo without docket.toml unaffected; undeterminable repo allowed; the push spellings the wrapper permits (`git push origin b:b`, with -u); pushes of several refspecs.
- If a test exposes a defect in the rule, fix it only if small and obviously right, with the test; otherwise report it.
- Do not edit the skills repo: say whether pi runs this hook (evidence, not reading alone: run pi's suite with HOUSE_GUARD_HOOKS_DIR pointing at this worktree's hooks if it supports that) and list any test additions pi needs.
- Do not install anything into ~/.claude/hooks.

## Skills
tdd; verify-before-claiming; code-review (Standards, Spec) against the base.

## Done when
Tests exist and pass in `task ci:run`; each acceptance line is evidenced.

## Report back
Cases covered, any defect found, pi evidence, commit SHAs, gate tail. Then send the report path.
