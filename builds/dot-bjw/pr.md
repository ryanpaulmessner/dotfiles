## Summary

Stop the Stop hook from telling coordinators to turn a held ticket into an owner step (dot-bjw). A coordinator
followed that advice and put a step on the owner's board that only passed on information.

```diff
 Stale holds:
-Do it yourself, check the fact directly, or file an owner step and re-hold with --waits-on owner.
+Do it yourself, check the fact directly, or release the hold. Leave a hold that records the owner's own answer.
+Never file an owner step only to pass on information.
```

The same wording is in the AGENTS.md Stop hook section. Which holds count as stale is decided by `go-state.py` in
the skills repo and is not changed here.

## Evidence

- **Before:** `test_stale_hold`, with its new assertions, failed on the old text.
  **After:** it passes; all 31 `test_stalled_go` tests and the commit check pass.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** small. Only the text of one coordinator reminder changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
