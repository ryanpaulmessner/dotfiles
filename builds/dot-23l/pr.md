## Summary

The commit guard's `git commit --all` check no longer writes Git's index, so it can't race another Git command in the same checkout for `index.lock`. What it allows and refuses is unchanged.

```diff
 if commit --all
-  git diff HEAD
+  GIT_OPTIONAL_LOCKS=0 git -c diff.autoRefreshIndex=false diff HEAD
 else
   git diff --cached        # unchanged: no index writes in 20 trials
```

Found by skills (sk-fbr); not the cause of the 12-19 index-lock failures, which were parallel Git calls in one build.

Tickets: dot-23l

## Evidence

Nothing to try by hand: the change is a race-free index read inside a guard.

- **Before:** `test_commit_all_does_not_write_index` failed: on Git 2.56.1, Trace2 showed one `index/do_write_index` for `.git/index.lock` during the guard's `--all` check.
  **After:** it passes with no index write event; `--all` still blocks an unstaged private key and an SSH secret path; a plain commit still blocks a staged one. `test_lint_approval`: 31 tests OK.
- Gates: `task ci:hooks` (256 tests OK, pi house-guard `all ok`) and `task ci:run` (`All CI checks passed`).

Not tested: macOS, and other Git commands that take `index.lock`.

## Merge Danger

**Door:** two-way

**Blast Radius:** commit guard

The guard is linked live: after merge every Claude Code `git commit --all` uses the new read.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
