## Summary

```diff
- task ci:run left a __pycache__ folder in the worktree, and publish then refused the dirty tree.
- GitHub ran none of the guard tests; two test files (roles, stalled Go) ran nowhere except by hand.
+ Every check task runs without writing bytecode; the worktree stays clean.
+ New task ci:hooks runs every guard test it finds. A new GitHub job, "Test: Claude guards",
+ installs the pinned shfmt and Python 3.14 and runs it on each pull request.
+ task ci:run (which runs on every commit) keeps the same seven fast guard test files.
```

The full guard suite takes about 73 seconds, so it is not added to the per-commit run (20 seconds today);
GitHub and the coordinator's publish gate run it.

## Try it

Nothing for you to run. On this pull request, the check list on GitHub shows a new entry
"Test: Claude guards".

## Evidence

**Before:** after `task ci:run`, `git status` showed `?? agents/claude-hooks/__pycache__/`. A failing test
planted in `test_roles.py` and `test_stalled_go.py`: `task ci:run` still printed "All CI checks passed".

**After:**

- `task ci:run` then `git status --short --ignored agents scripts backup`: nothing.
- The same two planted failures make `task ci:hooks` fail (`FAILED (failures=2)`); removed again, 166 pass.
- With shfmt missing locally, shell guard tests skip and say so (`skipped 'shell guard tests require shfmt'`).
  The GitHub job instead stops at `shfmt --version` before any test, so a broken install cannot show green.
- Simulated runner (empty home, only pinned shfmt and system tools): 166 tests, 1 skipped (the test that needs
  the skills checkout).
- Timing: `task ci:run` 19.5 s before, 20.6 s after.

**Not verified until the checks on this pull request finish:** the new job on GitHub's real runner (tool
install, Python 3.14 link). The coordinator reads that run before merging. macOS not checked.

## Merge Danger

**Door:** two-way. Revert restores the old task list and removes the job.

**Blast Radius:** commit checks for everyone committing in this repo (same tests, no bytecode), and one new
required-looking check on pull requests. If the new job is flaky on GitHub it blocks nothing by rule, but a
red check there should be read before merging. No hook behaviour changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
