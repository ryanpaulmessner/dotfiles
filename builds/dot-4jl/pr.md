## Summary

Docket now refuses to install until the shell guard declares which contract version it supports. `task claude:hooks` checks the guard against version 1 and writes that declaration.

```diff
 task claude:hooks
   register the guards
+  run the guard's own settings reader on every version 1 key
+  if it accepts them
+    write {"version":1} to ~/.config/docket/consumer-contract/guard-hook.json
+  else
+    remove the declaration and fail

 task doctor
+  fail if the declaration is missing, malformed or a different version
```

What the guard allows or refuses is unchanged.

Tickets: dot-4jl

## Try it

Run `task claude:hooks` from the main checkout. It prints the version it declared. Then run `task doctor`.

## Evidence

- **Before:** Docket's installer stops because the guard hook declares no version.
- **After:** `scripts/test_claude_hooks.py` passes in scratch homes. It covers the first write, an unchanged second run, `--check` never writing, bad files, a symlink, and two guards that can't read version 1. The existing guard tests also pass.
- **Not verified:** Docket's installer against the new file. That follows the merge, because the file must come from the merged installer.

## Merge Danger

**Door:** two-way

**Blast Radius:** install

`task doctor` fails on each machine until `task claude:hooks` runs there once. Docket also needs a separate declaration from the launcher's installer.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
