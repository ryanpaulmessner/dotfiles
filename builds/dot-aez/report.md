# dot-aez build report

Local commit `f64fa15d3bc6abed71f594aeb6551684dc9e0405` on `fix/dot-aez-launch-roles`. Reviewed against `e5ad71f47e897114e7974b96b92f4237cff55e79`. Clean worktree.

## Changed

Added `go` and `restart` to the existing `launch.py` verb set in `agents/claude-hooks/role_commands.py`. Extended `agents/claude-hooks/test_roles.py` with direct commands, command-scoped `COORDINATOR_HARNESS=codex` Python invocations, help and quoted ticket notes.

## Evidence and final gates

Before the fix the real shell hook allowed all 12 restricted cases (exit 0 instead of 2). Afterward owner-chat, conflicting and unknown identities each received exit 2 and the exact existing refusal for both verbs in both forms. Only inert JSON input reached the hook. The fixture used disposable repositories and a recording Herdr stand-in.

Homebrew was first on PATH. Full gates ran sequentially under `nice -n 19`.

- `python3.14 -B -m unittest -v test_roles` in `agents/claude-hooks` — 16 tests in 44.380s, OK on rerun.
- `task ci:hooks` — 183 tests in 231.830s, OK, no skips.
- `task -C 4 ci:run` — All CI checks passed. Commit hooks also passed, including the CI rerun.
- `git diff --check` — clean in both checkouts. The committed diff against the base also passed.
- Main checkout `docket check` — `{"valid":true,"errors":[]}`. A sandboxed repeat warned about Herdr liveness. The final check outside the sandbox returned clean. The linked checkout’s automatic commit hook also warned about ticket metadata and Go marks for other tickets. No records changed.

## Standards

Ready. No findings. The only production edit adds two values to the existing script table. Tests reuse the disposable fixture and its exact stderr assertion. No new subprocess or state logic. Nothing declined.

## Spec

Ready. No findings. Both verbs now follow the same policy as `start` and `round`. The tests cover both command forms for all three restricted identities, coordinators and unlabelled sessions. Help and quoted ticket notes pass without a Herdr lookup. Live dispatch is outside the brief.

## Risk

Ready. No findings in the diff. The main risk was blocking coordinator work or matching prose. The existing executable-word check still controls classification. Level 4 proof against the committed hook, from `agents/claude-hooks`:

```sh
python3.14 -B -m unittest -v test_roles.ShellRoles.test_restricted test_roles.ShellRoles.test_unrestricted test_roles.ShellRoles.test_reads_and_data_need_no_herdr test_roles.ShellRoles.test_fast_paths
```

```text
Ran 4 tests in 23.612s

OK
```

The first focused run saw `test_fast_paths` record `get loop --json` instead of `get test --json` for an unrelated `hc send` fixture. It passed unchanged alone, in the focused rerun, in full discovery and after commit. Cause unknown. The four-test command above is the shortest combined recheck.

## Remaining work

No further build work. No live launches, installation, ticket changes, push or PR. No test terminals to retire. Publication stays with the coordinator.

Standards 0, Spec 0, Risk 0. No fixes pending.
