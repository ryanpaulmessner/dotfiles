## Summary

When git doesn't answer in time, a shell command that might write a docket record is refused with a message that says so. Before, it got the generic "Owner action or unclear target: ask the owner through a docket question". What's allowed or refused doesn't change.

```diff
 docket-owner.py main()
-  GitTimeout -> exit 1              # same status as an unclear target
+  GitTimeout -> exit 6
 block-dangerous-shell.sh
   3 -> "could not tell where this script writes"
   4 -> approvals message
   5 -> "check docket guard paths"
+  6 -> "git did not answer within 2 seconds, so the guard could not tell whether this
+        command writes a docket record. Try again once git responds."
   * -> "Owner action or unclear target"
```

Follows dot-zxb (PR 121), which made the Claude file tools name git on a timeout; the shell wrapper maps exit statuses to fixed text, so it needed its own status.

Tickets: dot-3mx

## Evidence

You'd only see this when git hangs, so there's nothing practical to try.

- **Before:** with a hung stand-in `git`, `touch questions/a` was refused with "Owner action or unclear target: ask the owner through a docket question."
  **After:** refused in about 2 s with "git did not answer within 2 seconds, …".
- New tests pin the exact current text for statuses 1, 3, 4 and 5. Another test checks that the "2 seconds" in the shell message equals `GIT_LIMIT` in `docket-owner.py`.
- Gates at `3a75c1d`: `task ci:hooks` (223 tests and the house-guard test) and `task ci:run` pass.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** small, message only. `block-file-write.py` loads `docket-owner.py` but doesn't read `main()`'s exit status. Only the shell wrapper does, so nothing else sees status 6.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
