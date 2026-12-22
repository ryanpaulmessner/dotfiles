# dot-23l: Keep the commit guard off the index lock

## What changed

`agents/claude-hooks/block-sensitive-commit.sh` disables optional locking and index auto-refresh for the `git commit --all` worktree diff. The staged-diff fallback, plain staged-commit path, and secret checks are unchanged. `agents/claude-hooks/test_lint_approval.py` adds CLI regression coverage using scratch repos with inherited `GIT_*` variables stripped.

Commit: `d9ec32e453818e40f597f80e3a4519c476f63083` on `fix/dot-23l-commit-guard-index`. `git status --short` was empty after commit and after gating.

## Evidence

From `agents/claude-hooks/`:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v \
  test_lint_approval.Approval.test_commit_all_does_not_write_index \
  test_lint_approval.Approval.test_commit_all_blocks_unstaged_sensitive_content \
  test_lint_approval.Approval.test_plain_commit_blocks_staged_sensitive_content
```

- Before: `git commit -a -m x` passed the guard, but Git 2.56.1 emitted one Trace2 `index/do_write_index` entry for `.git/index.lock`, failing the new assertion. Both secret-blocking tests passed.
- After: all three tests passed. Trace2 confirms the diff ran and emitted no index write event. `--all` still blocks both an unstaged private-key marker and an SSH secret path. A plain commit still blocks a staged SSH secret path even when the worktree copy is clean.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_lint_approval`: 31 tests, `OK`. Main-checkout `docket check`: `valid: true`, no errors.

## Review notes

Reviewed against `2e671a4098e8b9ef7c3b99afb41a976923322c41`, in order:

- **Standards — ready, no findings.** The tests use the existing hook CLI and scratch-repo fixture. The Git overrides are local to a single command; no repo or user config is rewritten.
- **Spec — ready, no findings.** Only the `--all` diff command and its tests changed. The fallback and plain staged path are untouched. No settings or live hook installation changed.
- **Risk — ready, no findings.** The load-bearing fact is that the actual hook still reads the intended content without refreshing the index (level 4, CLI tests). The before/after Trace2 result and secret refusals verify this without relying on race timing. No claim is made about other Git commands taking `index.lock`; simultaneous Git operations and macOS were not tested.

## Final gates

The direct worktree runs passed in order: `ci:hooks` finished with `Ran 256 tests` / `OK` and the pi house-guard printed `all ok`; `ci:run` printed `All CI checks passed`.

Recorded after commit from the main checkout:

```sh
(cd ~/dev/dotfiles && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-23l \
  --gate 'nice -n 19 task --concurrency 4 ci:hooks' \
  --gate 'nice -n 19 task --concurrency 4 ci:run')
```

Closeout reported `check_gate dot-23l: ok` and `gates fix/dot-23l-commit-guard-index: ok`. `builds/dot-23l/gates.json` records both exit codes as `0` at HEAD `d9ec32e453818e40f597f80e3a4519c476f63083`.

No build work remains. No interactive test sessions were started. Finished gate terminals for coordinator cleanup: `t3gp`, `t3h1`, `t3h4`. Nothing was pushed.
