## Summary

```diff
 MINIMUM   # built-in protections, added to every live answer and used alone on fallback
   git_common:
-    ... docket/kept docket/questions docket/steps
+    ... docket/kept docket/questions docket/steps docket/work-branch
   owner_commands:
-    build-limit
+    build-limit work-branch
```

Tickets: dot-9iw

docket-a03 adds an owner-only record, `docket/work-branch`, and an owner command, `work-branch`. Docket's live list will name both, so nothing breaks when a03 installs. This puts them in the built-in list too, so an older docket's answer or a failed query still protects the record.

## Evidence

- **Before:** `test_work_branch_is_built_in` fails 3 checks. Without the entries, writes to `.git/docket/work-branch` are allowed, from an answer that omits it and on fallback (including from a linked worktree).
  **After:** `test_docket_owner` runs 42 tests, OK.
- The `work-branch` owner command has no separately testable effect today. The guard uses that list only to stop a docket command from passing as a read piped into a script, and `work-branch` isn't an allowed read either way. It's added so the built-in list matches docket's.
- The commit hook's `task ci:run` passed at af09ecf.

There is no Try it section: this only changes which writes the guard refuses.

## Merge Danger

**Door:** two-way

**Blast Radius:** agent guards

It only tightens. The hooks run from the main checkout, so every Claude and pi session uses it from merge.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
