# dot-zng — scoped Stop checks

Commit `41363c310891db0409ebb102a03b8a53a1f589bd` on `feat/dot-zng-scoped-stop-hooks`. No push. No child terminals.

`stalled-go.py` uses the existing holder snapshot from `coordinator.py`. Only the stalled repo query defers an unreadable peer to docket. A duplicate of the session’s own scope still conflicts. `recorded-asks.py` only unpacks the new return shape; questions stay checkout-wide. Updated AGENTS.md. Per t16s’s correction, repo and initiative coordinators block every turn with findings; global fingerprints are untouched.

## Evidence

Before the fix, `python3 -B -m unittest test_stalled_go.StalledGo.test_partition_stalled_work test_stalled_go.StalledGo.test_unreadable_peer_defers_to_docket_repo_scope` from `agents/claude-hooks` exposed five wrong queues (both tickets instead of the expected subset) and an empty Stop for an unreadable peer. The no-peer baseline passed. A further red test caught the duplicate-initiative case; only unique holders now count, matching dispatch.

Actual Stop stdout from the replay (stderr empty):

A and B live, A:
```json
{"decision": "block", "reason": "Stalled Go tickets:\ndemo-1: Task 1\nFor each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits."}
```
A and B live, B:
```json
{"decision": "block", "reason": "Stalled Go tickets:\ndemo-2: Task 2\nFor each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits."}
```
A and B live, repo: empty stdout (allow).

A gone: no A session to call. B:
```json
{"decision": "block", "reason": "Stalled Go tickets:\ndemo-2: Task 2\nFor each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits."}
```
A gone, repo:
```json
{"decision": "block", "reason": "Stalled Go tickets:\ndemo-1: Task 1\nFor each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits."}
```

Recorded docket argv: `stalled --json --scope A`, `stalled --json --scope B`, `stalled --json --scope repo` respectively. After A exits, B and repo use the same argv; docket changes the repo answer. No initiatives: `stalled --json`, both tickets. Every go-state invocation: Python `-E -s -B <go-state.py>`, script args `[]`, `HC_TERMINAL_ID` preserved (A, B or repo).

Added Herdr calls per Stop: **0**. Direct hook calls: `hc get <self> --json`, `hc ls --label role=coordinator --json`, one `hc get <peer> --json` per local same-checkout peer. Four calls with both initiatives, three after A exits, two without either. Dispatch's own reads are unchanged.

## Gates

- `nice -n 19 task -C 4 ci:hooks`: Ran 192 tests in 105.540s, OK.
- `nice -n 19 task -C 4 ci:run`: ✅ All CI checks passed. Commit hooks also passed; worktree ticket warnings for dot-98a and dot-hew only. Main checkout `docket check`: valid, no errors.
- `git diff HEAD --exit-code` clean. As at arrival, `git status -suall` lists only untracked `.pi/jev-lens.log` (harness log, left alone).

## Review notes

Reviewed `01a64c22d9fe2aa54b6bb8877403862cbe911c03...41363c3` in this session.

- Standards: ready, no open findings. Reused the identity scan rather than adding another label reader (laziness protocol). No new persistent state or commands.
- Spec: ready against the corrected brief. Repeated blocking, partial reads, checkout-wide questions, no-peer behavior and fallback covered. No open findings.
- Risk: ready. The relaxed peer rule only applies to the stalled repo query, not shell identity or question reminders. Post-commit targeted run of identity, questions, partial read, partition, unreadable peer and global fingerprint tests: `Ran 7 tests in 0.703s`, `OK`. No registration changes.

Remaining: real initiative runs await live coordinators. Stand-ins verify the hook boundary, not cross-process timing if ownership changes between reads. No deployment or live terminal tests performed.