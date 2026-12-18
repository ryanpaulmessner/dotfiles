## Summary

Stop the commit check from failing at random when the Mac is busy (dot-6ug). The Stop hook gave each cited-question
lookup only 350 ms, so a slow `docket` in the tests made a cited open question look missing.

```diff
 cites_open_question(text, checkouts)
-  for each citation, for each checkout, one after another
-    ask docket, wait at most 350 ms
+  start every lookup at once
+  return true as soon as one shows an open question
+  stop all lookups at the 2 s total
```

A slow checkout can now use the whole budget without hiding the others, and the hook still stops at 2 s.

## Evidence

- **Before:** the new test `test_busy_checkout_still_counts` puts a 0.6 s lookup behind a 6 s one. It failed on
  master.
  **After:** it passes. All `test_recorded_asks` tests passed 10 of 10 while the Mac ran 36 CPU-bound processes, and
  the commit check passed.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** small. At worst an agent gets one extra reminder in a turn.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
