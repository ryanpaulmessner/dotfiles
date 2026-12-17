# dot-ttt.32 · executable guide

Local commit `b7d898222cde30c356ac9b2c42c02eb065af654f` on `fix/dot-ttt.32-first-run-executable`, based on fetched `origin/master` at `82d76fc`. No push.

## Reproduction and fix

I verified the previous round against a local chmod, not Git's recorded mode. With `core.fileMode=false` the local copy was executable while the index still said 100644. In a new detached worktree of `82d76fc` the file was 644. `backup/first-run.sh` failed with permission denied (126), `task dot:backup-first-run` also failed (Task exit 201), and all six first-run tests raised PermissionError.

`backup/test_first_run.py` now checks the staged mode with `git ls-files -s` from the repo root. It failed with `100755 != 100644` even in the locally executable checkout. `git update-index --chmod=+x backup/first-run.sh` fixed both entry points without changing the script contents or Taskfile. The first commit attempt exposed a pathspec issue in the new test under the commit hook; using the repository-relative path fixed it. The normal hooks passed on retry.

## Try it and final gate

Fresh `git worktree add --detach` at `b7d8982`, no chmod or other setup. Git reported `100755`; stat reported `755`. Both commands below exited 0 after answering no:

```text
$ backup/first-run.sh
[1/8] Check the tools for your first backup.
restic 0.20.0 compiled with go1.27.4-X:nodwarf5 on linux/amd64
Found rsync. You can stop at any prompt and rerun this guide.
Read your private backup settings and identify the mounted drives? [y/N] Paused before reading settings.
$ task dot:backup-first-run
task: [dot:backup-first-run] backup/first-run.sh
[1/8] Check the tools for your first backup.
restic 0.20.0 compiled with go1.27.4-X:nodwarf5 on linux/amd64
Found rsync. You can stop at any prompt and rerun this guide.
Read your private backup settings and identify the mounted drives? [y/N] Paused before reading settings.
$ python3 -B -m unittest discover -s backup
Ran 24 tests in 4.363s
OK
$ task ci:run
8, 7, 7, 3, 8, 24, 16, 23 tests: all OK
✅ All CI checks passed
```

Both detached worktrees removed and verified absent. `git diff --check` passed; main checkout `docket check` valid with five unrelated stale go warnings. No owner settings or drives accessed; no real backup or timer change. No new terminals. The original worktree still has the pre-existing untracked `.pi/` only. Coordinator owns publication.