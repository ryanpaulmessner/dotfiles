## Summary

In a macOS terminal `/usr/bin` comes before Homebrew on PATH, so `python3` is the system 3.9 and a plain push stopped at once: "Guard tests need Python 3.14 or newer".

```diff
 taskfiles/ci.yml
+  vars.PYTHON = hook-python.sh --resolve   # tries python3.14 by name, like the guards
-  python3 -B ...                           # hook-file, claude-hooks, backup, dispatch-recheck tests
+  {{.PYTHON}} -B ...
-  python:check uses python3
+  python:check uses {{.PYTHON}}
 test_docket_owner.py, test_merge_approval.py (test_missing_docket)
-  link the first python3 on PATH into the cut-down tool folder
+  link the running interpreter
```

Tickets: dot-p24

## Evidence

- **Before:** `git push origin master` from the owner's terminal failed in 0.11 seconds with `task: Guard tests need Python 3.14 or newer.` (`zsh -ic 'python3 --version'` prints 3.9.6.)
- **After:** with `PATH=/usr/bin:/bin:/usr/sbin:/opt/homebrew/bin:~/.local/bin` (system Python first), `task ci:run` passes: all nine suites OK. Before the test change, the same run failed `test_missing_docket` in two suites because they linked `/usr/bin/python3`.

## Merge Danger

**Door:** two-way

**Blast Radius:** checks

Only the CI tasks and two tests change. If `hook-python.sh` finds no suitable Python the tasks fall back to `python3` and the precondition still stops them.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
