# dot-22c report: merge and push rules for ticket folders linked to a code repo

Status: complete. Committed locally on `feat/dot-22c-linked-guards` as `4426611`. No push, PR or merge. `require-merge-approval` is untouched.

## What changed

- `agents/claude-hooks/link_guard.py` (new): reads listed ticket folders from the Docket config, matches a folder whose committed `docket.toml` sets `code_repo` and `work_branch` against the checkout (by git common dir, so worktrees match). Holds the refusal texts. Fails closed as specified.
- `agents/claude-hooks/block-dangerous-shell.sh`: walker calls the link checks for `git` and `closeout.py publish`. The merge checker now runs whether or not the approval switch is on, but only for `gh pr merge`. The approval check still runs only when the switch exists.
- `agents/claude-hooks/merge-approval.py`: base check for linked checkouts (`gh pr view --json baseRefName` must equal the work branch). Approval is required only when enforced. Pin requirement is relaxed when not enforced.
- Tests: `test_linked_guard.py` (new, 104 focused tests across this file, `test_merge_approval`, `test_dangerous_shell`, `test_branch_ticket`, `test_roles`). `test_merge_approval.py`: only the `gh` stub gained a `pr view` branch. Existing test bodies are unchanged (checked against `master`).
- `AGENTS.md`: Claude shell hook section, paragraph "Linked code repos".

## Behaviour

- Direct `git push` whose checkout is a linked code repo (any role, any form: feature, work branch, default branch, force, `+refspec`, `--mirror`, `--delete`, `:ref`): refused.
- `gh pr merge` into a linked repo whose base is not the work branch: refused.
- `closeout.py publish` from a linked ticket folder: allowed only for `role=coordinator` without a scope. Builds, owner chats, scoped coordinators and unknown identities are refused. Covered direct, `python`, `uv run`, `env` and `nice` forms.
- Failure closes: unreadable config, unreadable listed `docket.toml`, invalid link, missing code repo or listed folder, ambiguous match, and unknown checkout (when any link exists). Each refusal names its reason.
- Unlinked: same results. With no config file, or with no link, the guard makes no extra lookups.

## Evidence

- Red first: new tests failed before the implementation (32 failures on the first run). Unlinked, missing-config and owner-chat cases passed before the change, as they should. Found in review, then captured red: `git --git-dir <path> push` and `--work-tree` were treated as not a push (2 subtests failed on old code, pass now). Found by writing the publish-wrapper test: `uv run closeout.py publish` was not detected (failed red, passes now).
- Focused: `python3 -B -m unittest test_linked_guard test_merge_approval test_dangerous_shell test_branch_ticket test_roles` with `/opt/homebrew/bin` first: 104 tests, OK (168 s).
- `task ci:hooks`: 245 tests, OK (379 s). Log: `/tmp/ci-hooks-dot22c.log`.
- `task -C 4 ci:run`: all checks passed. Log: `/tmp/ci-run-dot22c.log`. The commit-msg hook ran `ci:run` again and it passed.
- `git diff --check`: clean. No `__pycache__` in the worktree.
- Private-name check: `git diff --cached master` with grep for `brand`, `cms`, `messner`, `skills-worktrees`, `sk-2gg`, `dev/work`, `/Users/`, `sk-rsl`, `coordinator_start`, `darkroom`, `work_mac`: no matches. Tests use only `example/*` names.
- Browser checks: none (no UI, no preview). Visual change: no.

## Commit history note

- First commit attempt was refused by the existing push-form rule because the commit message text contained the Git command name and the push verb. The refusal text was: `agents may only push a named feature branch with its destination spelled out`. The command: `git -C ~/dev/dotfiles-linked-guards commit -m ...` with a body that named the rule. Per the coordinator's answer, the message was reworded to describe the rule in words and committed with `-m`. The guard was not edited. The coordinator will ticket the false positive.

## Review notes

Code review run sequentially on the diff against `210b7477788ff2cddb7d9b260edc7043dbacdd93` (Standards, Spec, Risk), without subagents.

### Standards
- Fixed: `--git-dir` / `--work-tree` / `--namespace` / `--config-env` consumed no value, so the value was read as the subcommand (bypass). Test added, red then green.
- Fixed before tests: `require_approval` was given the hook cwd instead of the checkout (a regression I introduced; caught by the existing merge tests).
- Open, minor: `git -C <relative path>` with an unknown cwd is treated as unknown, which refuses only when a link exists. Conservative, not a bypass.
- Open, minor: `Refusal` is used for both refusals and "cannot decide". Behaviour is the same; the name could be clearer.

### Spec
- Covered: every item under How to check, plus the Done-when list, apart from the decision noted below.
- Open decision: "a merge into the work branch still needs the recorded approval for the current head". With `require-merge-approval` off, a linked work-branch merge passes without approval, the same as unlinked merges today. The brief said not to switch the check on for linked repos, so I read "still" as "as now". With the switch on, approval is enforced for linked merges. Please confirm this reading.

### Risk
- Persistence, wire formats, public APIs: none. Shared config: read-only use of the Docket config. No writes. Concurrency: none.
- Behaviour change, by design: on a machine where any link exists, unknown checkouts and unparseable merges refuse. A listed folder path that is missing blocks pushes and merges everywhere until fixed. Check that the listed repos exist on each machine before enabling links.
- Behaviour change: with a link present, an unlinked merge without the switch now calls `docket pull checkout` (and `gh pr view` for the base check happens only for linked checkouts). If docket is too old for that command, the merge refuses. Only on machines with links.
- Cost: each `git push`, `closeout.py` or merge command runs the config read and a few git probes.

## Residual gaps

- Git aliases (`git p ...`) and other tools that push (`gh repo sync`, third-party clients) are not resolved.
- `cd` tracking follows document order, not subshell scope. `(cd linked); git push` is over-refused, not missed, but a `cd` inside a loop or function is not tracked.
- `closeout.py` detection is by the adjacent words `closeout.py publish`. A wrapper that hides the script name (for example a shell alias) is not detected.
- Not switched on: `require-merge-approval` for linked repos. The owner enables it after this ticket's tests pass.

## Decisions to confirm

1. A missing config file means no links (keeps existing tests and machines without Docket unchanged). A present but unreadable config refuses everywhere.
2. Work-branch merges in linked repos need approval only when the switch is on (see Spec).
3. A listed folder that is missing blocks pushes and merges everywhere until fixed (fail closed, per the brief).

## Remaining work

- Ticket the commit-message false positive in the push-form rule (coordinator).
- Confirm decisions 1–3 above before enabling links on any machine.

## Try it

Not user-facing. No preview unit, no walkthrough. Commit: `4426611`.
