# dot-b7j — ready for coordinator review

Commit `afac7d204637756ab5586fb903d4a92010640b77` on `refactor/dot-b7j-guards-read-docket-facts`. `agents/claude-hooks/docket-owner.py` now reads the inventory lazily once per process, `merge-approval.py` asks docket for the checkout instead of walking origins. Both queries have 2 s timeouts, strict keys and types, no GIT_* and trusted XDG settings. Updated AGENTS.md and hook tests. No push, PR, install or new terminals. Pre-existing untracked .pi/ untouched.

## Inventory before edits

- Guard: Git common/private, .git and XDG data home `docket/approvals` (absolute ban); `docket/{go,hold,build-limit,migrated}` (broad scratch check); top-level `questions`, `steps`; shell `tickets/` + go; XDG config `docket/config.toml` (file writes, shell global/builds). All commands with `--owner` or `--ryan` including `=`, special global `build-limit` config isolation; unflagged `ui send answer|go|ungo` requires runtime isolation. No list of other flagged verbs. Invocations cover docket, docket-cli and Cargo variants.
- Live `docket guard paths --json`: git_common docket/{approvals,build-limit,go,hold,kept,migrated,questions,steps}; checkout questions, steps; data_root ~/.local/share/docket; data approvals, pulls, remote, requests.json, sent-back; config ~/.config/docket/config.toml; owner_flags --owner, --ryan; owner_commands build-limit, check, go, park, question answer, question reopen, remote act, repo add, step cannot-do, step done, triage, unpark; owner_ui_send answer, go, ungo.
- Difference: explicit Git kept/questions/steps (questions and steps previously subject to checkout fallback), four extra data entries excluding approvals. All listed commands already covered when flagged; unflagged non-owner forms must stay usable. Legacy tickets/go and broader old matches not in inventory must remain. Live pull checkout for dotfiles #1 returned tracked and the absolute main checkout.

Shell hook medians (21 subprocesses per command per version, installed docket, same worktree): echo ok 43.96 → 43.53 ms (-0.43); docket ready 44.32 → 53.07 ms (+8.75). No ordinary-command regression over budget.

## Standards

Reviewed 5f7f2c9705d3caaec963598b64007c09d55003fa...afac7d2. No Critical/Important open. Hook tests use scratch Git and XDG homes with inert payloads. Minimal status 5 and exception branches only in block-dangerous-shell.sh and block-file-write.py, as authorized by t16s. Minor: direct Python test scripts importing test_docket_owner can leave an untracked __pycache__ under agents/claude-hooks; use PYTHONDONTWRITEBYTECODE=1 for CI. No unrelated ignore edits. No standards judgments deferred.

## Spec

No open findings. Fixed during implementation: keep the prior flag regex boundary; require historical protections in the response rather than accepting a shorter list. The minimum is a validation floor, not a fallback. `owner_commands` is validated, not a denial list: flagged commands are checked even when unlisted, unflagged forms remain available, and `owner_ui_send` supplies direct owner-only actions. Tests `test_inventory_only_records` and `test_inventory_only_owner_actions` went red on baseline (11 failures together across shell/file), as did `test_untracked_checkout` (5 failures). Additional named tests cover omissions, missing/slow/nonzero queries, invalid schemas, XDG aliases, single lazy lookup and both wrapper errors. Deferred: pi skills entry point, docket internals and real merges, all out of scope.

## Risk

No Critical/Important findings. Deployment dependency: when main updates, live hooks need a docket with both queries on PATH. This machine's binary answered both. Missing commands, unexpected keys, duplicate keys, unsafe names, root mismatch and lost minimum protections block rather than silently trusting an older inventory. No persistent cache. Read-only checkout discovery never grants merge permission: the existing five-field `pull show` and literal pin still have to match. Named malformed approval, moved head and checkout tests passed even with a valid approval fixture supplied for negative checkout cases.

Replay: 40 top-level ~/.claude/projects/*/*.jsonl transcripts; 15,241 Bash payloads through baseline and final docket-owner.py main in memory, original cwd, current filesystem, shared per-process lookups, no execution of commands. 14,899 allowed both, 196 status 3 both, 146 status 1 both. Zero differences. Not a replay of the entire shell wrapper or merge path. No live gh calls, real approvals, macOS run, deployment or pi skills check. No browser or design work. No changes to the existing limitations of literal shell parsing claimed.

## Observed wrapper refusals (exit 2)

```
BLOCKED: Owner action or unclear target: ask the owner through a docket question.
Command: touch .git/docket/future/a

BLOCKED: Check docket guard paths --json and run task docket:install if outdated.
Command: docket ready

BLOCKED: No tracked checkout for https://github.com/example/project/pull/42 (watch_only). Check docket repos and GitHub origins.
Get the SHA: gh pr view <number> --repo <owner/name> --json headRefOid
In the PR repository, run this command alone: gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
Command: gh pr merge 42 --merge --repo example/project --match-head-commit aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
```

## Final gates

- `nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks`: Ran 135 tests in 53.531s, OK.
- `PYTHONDONTWRITEBYTECODE=1 nice -n 19 task -C 4 ci:run`: ✅ All CI checks passed. Commit hooks also passed formatting, gitleaks, docket check, conventional commits and CI.
- Main `docket check`: {"valid":true,"errors":[]}. `git diff 5f7f2c9...HEAD --check`: clean.

Standards: one minor bytecode artifact (removed locally); Spec: none open; Risk: none open. Remaining: coordinator publication and ticket closure.

## Round 2

Owner decision dot-q-dc299288709bc930 supersedes round 1’s outage behavior. Commit `31e4ce629f072c948d3da6a3b70cd8c573c609f1` after `afac7d2`. `docket-owner.py` shares one query outcome (including failure) per process. Missing, slow, nonzero or invalid answers now use built-in protections for writes and refuse recognized docket invocations. No disk cache. `AGENTS.md` documents this. No changes to the shell/file wrappers or merge code this round. As clarified by t16s, merge requires working pull checkout and pull show, **not** guard paths. An approved pinned merge passes if only guard paths is down.

### Standards

Reviewed `5f7f2c9705d3caaec963598b64007c09d55003fa...HEAD`. No open Critical/Important findings. Existing tokenizer still checks every candidate for owner actions and writes. Only ambiguous mentions during query failure use the shfmt AST, from the hook directory, Bash then zsh, 1 s timeout per call; failed parsing refuses. The same source is parsed once per process. A standalone scratch-HOME shfmt version probe auto-provisioned shfmt 3.14.1 via mise under `/tmp/example`; the tests now pass MISE_DATA_DIR and ASDF_DATA_DIR for access to the installed pin. No repo install, sync, deployment, child terminals or publication.

### Spec

Checked MINIMUM against `5f7f2c9:agents/claude-hooks/docket-owner.py` lines 32, 88–111, 209–217, 301–333 and 372–425. Matches the pre-change Git stores go/hold/build-limit/migrated and approvals, checkout questions/steps, data approvals, owner flags --owner/--ryan, special build-limit handling and ui send answer/go/ungo. Config resolves at XDG config home, legacy tickets + go stays separate, scratch and approval checks remain. No known missing protection. The explicit trade-off: data/pulls and other inventory-only entries are writable during failure. Tests pin both this and recovery on the next invocation.

Red first: 5 fallback failures, then 11 operand failures, then quoted substitutions and split-word cases. Fixed overblocking of operands, comments, quoted data and heredocs, and a missed escaped-newline invocation. Tests cover direct, wrapper, cargo, subshell, pipeline, shell strings, parser failure, one attempt, fallback config/hold/questions/approvals and ordinary writes. Observed with failing stand-in: `mkdir scratch` exit 0; `touch .git/docket/hold/ticket` exit 2 `BLOCKED: Owner action or unclear target: ask the owner through a docket question.`; `docket ready` exit 2 `BLOCKED: Check docket guard paths --json and run task docket:install if outdated.` Debug line: `Docket: guard paths unavailable; using built-in protections.` The shell wrapper still discards helper stderr.

### Risk and replay

Replayed 40 top-level Claude transcripts through baseline and final owner main with recorded cwd and inert Bash payloads, in memory as above. With a failing stand-in, 15,409 total: 11,322 unchanged 0, 159 unchanged 3, 114 unchanged 1. All 3,814 different statuses became 5: 3,741 from 0, 37 from 3, 36 from 1. No refusals became allows. AST and nested-shell review of differences: 3,795 direct, 9 sh -c, 1 zsh -fc, 6 wrapped (timeout, setsid/nohup twice, mise exec, time twice), **3 ambiguous** (prefixes `mk`, `L`, `probe` with a docket argument). These three unknown wrappers are refused per t16s; they might be data rather than commands. Zero differences identified for unambiguous non-docket calls. With installed docket: 15,411 calls, 15,065 allowed, 196 status 3, 150 status 1, zero changes. Counts grew between runs as sessions continued. No command bodies executed. No open Critical/Important findings. Not verified: semantics of unknown user functions, real merge, deployed hooks, macOS or pi integration.

### Final gates

- 21 runs per command with installed docket: `echo ok` 43.96 → 45.81 ms (+1.85); `docket ready` 44.32 → 57.32 ms (+13.00).
- `nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks`: Ran 142 tests in 61.456s, OK.
- `task ci:run` via lefthook commit-msg (nice 19, TASK_CONCURRENCY=4): ✅ All CI checks passed. Formatting, gitleaks, conventional commit, main `docket check` and `git diff 5f7f2c9...HEAD --check` passed. Only pre-existing `.pi/` untracked.
- No outstanding build work; coordinator owns publication and closure.
