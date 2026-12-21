## Summary

Stop the shell guard refusing message text that names a destructive Git command (dot-snb). The hard reset, forced clean, forced branch delete and broad checkout or restore rules matched raw command text, so a commit message, a quoted terminal message or a docket note naming one was refused. dot-585 fixed the same problem for pushes.

```diff
 block-dangerous-shell.sh
-  grep the raw command for the four Git patterns
+  shfmt walk: check_destructive_git(name, args) on executed words only
+    same refusal texts; follows env, timeout, xargs, sh -c, bash -c, eval, git -C, /usr/bin/git
+    a computed command name or argument that could match is refused
+  walk fails -> check_destructive_git_fallback runs the old grep patterns
```

Tickets: dot-snb

## Evidence

- **Before:** the original hook refused all 15 quoted-message cases in the new tests and allowed 40 wrapper and computed forms the brief requires refusing.
- **After:** `test_dangerous_shell.py` passes all 37 tests; `task ci:hooks` ran 261 tests OK; `task -C 4 ci:run` passed. A coordinator probe of 31 forms through the real hook refused every real command with its original text and allowed `reset --soft`, `clean -n`, `branch -d`, `checkout <branch>`, a commit message and a docket note naming the commands.

## Merge Danger

**Door:** two-way

**Blast Radius:** guards

Too loose a check would let a destructive Git command through. The old patterns remain the fallback, and a revert restores them as the only check.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
