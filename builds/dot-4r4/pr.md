## Summary

The shell guard no longer refuses a read-only `python3 -c` filter just because its text names a docket record folder, such as `d.get("questions",[])`. Scripts that write into a record folder, or whose destination it can't tell, stay refused.

```diff
 script_destinations(source)
   tree = parse(source)
+  if no $ or ` in source and read_only_python(tree, piped)
+    return                      # proven plain data filter: no destinations
   …existing write-target and record-mention checks…
```

`read_only_python` is an allowlist, not a denylist. It accepts only:
- `import json, sys`;
- literals and plain names;
- `.get` on names the script itself bound;
- `isinstance(x, dict|list)` and `print(...)` without keywords;
- `json.load` from piped `sys.stdin` or from `open()` with a default or literal read mode.

Anything else falls back to today's checks: other calls or attributes, rebinding `json`/`open`/`print`, `exec`/`eval`, f-strings, keywords, or a non-literal mode. Shell redirects are still checked separately.

Reported by skills: `docket question ls --json | python3 -c '…d.get("questions",[])…'` was refused with "Owner action or unclear target"; the trigger was the word `questions` matching the checkout record folder.

Tickets: dot-4r4

## Evidence

Nothing to try by hand beyond running a read-only filter like the one above.

- **Before:** the three read cases (a literal `.get("questions")`, a piped `docket question ls --json` filter, a filter over `json.load(open(path))`) each exited 2 with `BLOCKED: Owner action or unclear target`.
  **After:** `InlinePythonRecords` → 5 tests OK, run against the real hook in a disposable checkout with `questions/` and `steps/`. Still refused:
  - `open("questions/q.md","w")`, `Path("steps/x").write_text`, `os.remove`;
  - a non-literal `open` mode, and `exec`/`eval`;
  - a read-only filter whose output is redirected into `steps/`.
  Existing `test_dangerous_shell.py` and `test_git_limits.py` unchanged and passing.
- Gates: `task ci:hooks` and `task ci:run` → exit 0.

## Merge Danger

**Door:** two-way

**Blast Radius:** shell guard

Linked live: after merge, Claude Code and pi allow these read-only filters. The allowlist is narrow; a revert restores the old refusal.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
