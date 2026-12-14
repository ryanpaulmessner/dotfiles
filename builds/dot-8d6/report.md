# dot-8d6 — ready for coordinator review

Commit `e1c3ba3e81dfb6812ef83f049b26f5a29fee9a1b` on `feat/dot-8d6-stalled-go-stop-hook`. No push, PR, registration, new terminal or child agent. Ticket claimed and left in progress. Only the pre-existing untracked `.pi/` remains in status.

## Changed

`agents/claude-hooks/stalled-go.py` blocks the first Claude Stop for `accounted.kind == stalled` only. It shares session and checkout checks with `recorded-asks.py` via `coordinator.py`. Updated the registration fragment, installer requirements and AGENTS.md. No pi changes.

Global routing comes from `docket coordinator --json`: the installed CLI returns per-checkout `source=global` with `address`. The docket-roles checkout's CLI tests also specify `covered` with `global_address` and a separate non-path global record. Fixtures cover both. Only fallback paths for this terminal count. The global reminder leaves actions to the repo coordinator per dispatch/global.md. Any failed or skipped check suppresses the whole block and emits one diagnostic.

## Evidence and final gates

- Main checkout `docket stalled --json`: actual building and held records, skipped empty. `docket check`: valid, no errors; warnings for five stale Go marks and an unreachable dotfiles coordinator (four Go marks waiting).
- Red: new replay tests initially failed without the script; both global tests failed before routing was wired. Green: `python3 -B -m unittest discover -s agents/claude-hooks` → `Ran 96 tests in 27.866s`, `OK`. Includes unchanged recorded-asks tests, mixed/clean fixtures, scope, continuation, routing, skipped, absent docket, exit 2, malformed JSON and timeout.
- `task ci:run` → `✅ All CI checks passed` (also passed in commit-msg). Pre-commit formatting, gitleaks and ticket check passed. `git diff --cached --check` clean before commit. CI runs recorded-asks separately, not the new suite; retain the discovery command above.
- Ran both exact Stop fragment commands through a scratch HOME hook symlink with fake hc and docket, no question in the assistant message. Both exited 0, stderr empty. Recorded-asks stdout empty for both. Stalled-go stdout for one stalled ticket:

```json
{"decision": "block", "reason": "Stalled Go tickets:\ndemo-1: Task 1\nFor each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits."}
```

Clean (building) stdout: `''`; stderr: `''`; exit 0.

## Review against c4e2134080f4398c0be85622ecd4026c5fdf11a4

- Standards: no open or fixed findings. Shared scope, isolated Git environments, no tracked machine paths, no persisted turn state. Nothing declined.
- Spec: no open or fixed findings. Checked the four boxes against the ticket and brief, including Claude-only scope. Docket's classification itself is outside scope.
- Risk: no open or fixed findings. The scratch registration replay proves both hooks import the shared module under `-I` through the symlink. Existing merger and recorded-asks tests pass. Live Claude orchestration and live global routing were not exercised; fixture checks only for global routing.

## Remaining

Coordinator owns publication and registration after merge. Live registered hook not verified because registration is prohibited in this build. No browser or preview applies. No terminals to retire from this build.
