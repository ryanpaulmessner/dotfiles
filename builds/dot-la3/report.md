# dot-la3 — pin merges to the approved commit

Commit `d0fd739e04c8c6663ade541a6fd32015aa2130cf` on `feat/dot-la3-merge-guard-approved-commit`. First four acceptance checks passed locally. No push, PR, installation, or terminal started. Pre-existing untracked `.pi/` untouched.

**Hold publication and merge until docket-fq7 is merged and installed.** The installed writer omits the head; the new guard refuses those approvals. Fresh approvals are required. After merge, the docket coordinator must rerun `verify-merge` (box five). No real new-format docket records, GitHub calls, merge, racing push or queue behavior verified. Use immediate merges only.

## Evidence

Red first: approved A/current B/pin B returned 0 instead of 2 on the original hook. Missing, duplicate and wrong pins and `--auto` also returned 0 before parser changes. Replayed PreToolUse JSON through the committed shell hook with scratch repositories, fake docket and fake gh. Match returned 0 without stderr for `gh pr merge 42 --merge --repo example/project --match-head-commit aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`. Actual refusals (exit 2; common guidance quoted once, command echoes omitted):

```text
BLOCKED: The approved head differs from the current head for https://github.com/example/project/pull/42. Checked /tmp/tmpx45940pd/project. The owner must approve again on the Pull requests screen.
BLOCKED: No recorded head on the approval for https://github.com/example/project/pull/42. Checked /tmp/tmpx45940pd/project. The owner must approve again on the Pull requests screen.
BLOCKED: Require --match-head-commit with the full 40-hex SHA.

Get the SHA: gh pr view <number> --repo <owner/name> --json headRefOid
In the PR repository, run this command alone: gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
```

## Review against 3e5703903b21f81d46edc017ceb29d585a148b3a

### Standards
Ready. No open findings. Scratch Git uses an explicit environment without inherited GIT_*; the existing switch, shared parser and origin resolution remain. No new state lifecycle.

### Spec
Ready. No open code findings. Compared with the proposal: isolated docket lookup in `require_record(url, head, cwd)` for the planned store swap. Split failures instead of reporting all failures as unreadable approvals; check the record before comparing the pin so even a stale pin explains reapproval. Routed checkout errors through the shared guidance and removed auto from the boolean allowlist. Updated both AGENTS files and agents/README.md; the workspace spec has no command form. Deferred only box five as directed.

### Risk
Ready for handoff, not rollout. No code findings. Replayed the two-argument `require_approval` API directly: match True, moved False, legacy False, valid approval without a command True. The command path independently refused that missing pin. This preserves docket's file comparison API. Deployment order and real server enforcement remain outside this build.

## Gates

- `nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks`: `Ran 111 tests in 40.346s`, `OK`.
- `task ci:run` via commit-msg under nice 19: `Ran 26 tests in 10.004s` (merge tests), `OK`; `✅ All CI checks passed`, `✔️ ci (12.35 seconds)`. Conventional commit, staged format and gitleaks passed. `git diff --check` clean. Standalone dprint found no applicable Markdown files.
- Main `docket check`: valid; existing warnings on completed epics dot-6el, dot-om7, dot-ttt. Pre-commit docket check valid with unrelated dot-7zo warning.

The live guard blocked a CLI help probe; I did not retry the probe. Exact refusal:

```text
BLOCKED: Unsupported flags or ambiguous pull request.
In the PR repository, run this command alone: gh pr merge <number> --merge --repo <owner/name>
Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. Do not ask for approval.
Command: python3 -B -m unittest discover -s agents/claude-hooks -p test_merge_approval.py -k test_pin 2>&1 | grep -E 'FAIL|AssertionError' | cut -c1-130; gh pr merge --help | grep -E 'auto|match-head'
```
