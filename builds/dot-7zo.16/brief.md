# Brief: dot-7zo.16 — Merge approval hook misses split spellings of gh pr merge

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-mergeguard on fix/dot-7zo.16-merge-guard-tokenise. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-7zo.16 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-7zo.16/report.md, not inside this worktree. Then run `hc send t1 "[dot-7zo.16 report] /home/rpmessner/dev/dotfiles/builds/dot-7zo.16/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: e3740120e01d27b7fbb450b8b49e58ca4e9c055e (current master plus this ticket; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.

Repo notes that replace anything above that is docket-specific: this is the dotfiles repo. Its gate is `task ci:run` (also run by the commit-msg hook); commits are conventional (`cog verify`). There is no scripts/gate.sh, no scratch window and no protected Rust config here. Report path: /home/rpmessner/dev/dotfiles/builds/dot-7zo.16/report.md.

## Goal
The merge approval rule cannot be skipped by writing `gh pr merge` with its words split by quotes or a line continuation. Read `docket show dot-7zo.16` and AGENTS.md.

## Read first
agents/claude-hooks/block-dangerous-shell.sh (the wrapper: how it decides to call merge-approval.py) and agents/claude-hooks/merge-approval.py (its own dispatch, tokenising and target parsing); agents/README.md on the hooks; the verification runner and its skill, read only: ~/dev/utils/docket-formal/.agents/skills/verify-merge/ (verify-merge.py lists every spelling and what is expected); ~/dev/utils/skills/pi/house-guard/index.ts and test.ts, read only (pi calls these hooks).

## Decisions already made
- Decide on shell-tokenised words. The wrapper must not gate the Python check on a raw substring: either hand every command that mentions gh to the Python check, or do the word joining first. The Python check tokenises before it looks for the subcommand. Prefer one place that knows the grammar (Python), with the wrapper only delegating.
- Fail closed: a command that names gh and cannot be tokenised or understood, where a merge cannot be ruled out, is refused with a message saying what to write.
- Never execute any part of the supplied text.
- Keep every currently allowed form working (see the house-guard tests' allowed spellings) and the rule's off switch behaviour unchanged.
- The four conservative denials the runner reports (redirection and comment forms with approval) may stay.
- Do not edit the skills repo or docket: if pi needs test additions, list them for the coordinator.
- The live hooks in ~/.claude/hooks are symlinks or copies of these files: do not install; the coordinator does that after the owner approves the pull request. Find out which (symlink or copy) and say so in the report.

## Skills
tdd: add the failing spellings as test cases first, in whatever test file the hooks already have here (if none, add a small unittest beside them and wire it into `task ci:run` only if that needs no lint config change: otherwise say so); verify-before-claiming; code-review (Standards, Spec, Risk: this is a guard) against the base.

## Done when
The runner (`python3 ~/dev/utils/docket-formal/.agents/skills/verify-merge/verify-merge.py "$PWD/agents/claude-hooks" ~/dev/utils/skills/pi/house-guard/index.ts`) reports zero unsafe allowances against this worktree's hooks; note that its pi column loads the installed hooks unless pointed here: read the runner and say what the pi column actually exercised; `task ci:run` passes; a currently valid approved merge spelling is still allowed in the tests.

## Report back
What changed, the runner's before and after summary lines, tests, whether live hooks are symlinks or copies and what installing takes, commit SHAs, gate tail. Then send the report path.
