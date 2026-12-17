# dot-zjd — ready for coordinator review

Commit `2aa2bc9021566dfea84abd2c9712649c001643d2` on `feat/dot-zjd-stop-hook-stale-holds`. Extended `agents/claude-hooks/stalled-go.py`, added Stop replays to `test_stalled_go.py` and updated the Claude Stop reference in `AGENTS.md`. No registration, pi or live settings changes. No terminals started. Only pre-existing `.pi/` remains untracked.

## Actual block reasons

Captured from separate scratch Stop events, each with `decision: block`:

```text
Stale holds:
demo-2 (95 minutes): waiting for logs
Do it yourself, check the fact directly, or file an owner step and re-hold with --waits-on owner.
```

```text
Unreported builds:
demo-3: builds/demo-3/report.md
Read each report and review the build.
```

## Evidence and final gates

- Main checkout: installed `go-state.py` returned exit 4, board `empty`, all three lists empty. `docket update dot-zjd --status in_progress` followed by `docket check`: `{"valid":true,"errors":[]}`. The worktree commit hook separately reported valid with ticket warnings for dot-7zo, dot-zds and dot-zjd.
- `python3 -B -m unittest discover -s agents/claude-hooks -p test_stalled_go.py` with `-k stale_hold` initially failed `AssertionError: '' is not true`. Report and combined cases then failed for missing demo-3. Failure-isolation cases caught lost findings and mislabeled errors. Final module: `Ran 15 tests in 6.973s`, `OK`. Original test methods unchanged; shared setup supplies a clean exit-4 script.
- `python3 -B -m unittest discover -s agents/claude-hooks`: `Ran 103 tests in 34.606s`, `OK`.
- `task ci:run`: `✅ All CI checks passed`, also passed at commit. `git diff --check` clean. No leaks found.

## Standards

Reviewed `git diff 6288f30612ddc7ecf82e7392dbaebb19829c0ee1...HEAD`. Ready. No findings to fix or open. Scratch Git uses an isolated environment, the script path comes from HOME, and the hook keeps existing scope and registration. Declined: none.

## Spec

Ready. No findings to fix or open. One response includes all three groups. Exits 0/3/4, missing script, invalid results, timeout, failed/skipped docket, global routing and continuation are covered. Declined: none.

## Risk

Ready. No findings to fix or open. Level 4 evidence: a post-commit replay with four fallback repos and a 20s script per repo printed `global timeout: 11.04s, 4 stalled findings, go-state.py check unavailable.` The shared deadline preserved the other source's findings. A real scratch linked worktree with a coordinator label printed `linked worktree: silent`. Clean and continuation events were silent. Re-run the focused module before publication. Declined: dispatch's own classification of unread reports is outside this hook; it consumes the supplied list.

Standards 0 / Spec 0 / Risk 0. No live Claude turn, real stale hold or missing report was staged. No deployment, push or PR. Coordinator owns publication and ticket closure.
