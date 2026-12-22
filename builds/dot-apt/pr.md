## Summary

When the shell guard cannot read who is asking from Herdr, it now says so instead of telling a coordinator it is owner chat. The command is still refused.

```diff
 role in (owner-chat, conflict, unknown) and the target is not an unlabelled terminal
+  if role is unknown
+    refuse: "Herdr identity unknown: lookup timed out or failed; retry the command."
   refuse: "coordinator-only: write an instruction note on the ticket instead"
```

Tickets: dot-apt

## Evidence

- **Before:** `test_roles.ShellRoles.test_coordinator_listing_timeout` (a coordinator whose `hc ls --label role=coordinator` stalls past 2 s runs `docket hold demo-1`) failed. The hook blocked the command but said `coordinator-only`.
  **After:** `python3 -m unittest test_roles` passes all 20 tests. Owner chat still gets `coordinator-only`, and a coordinator with a working lookup can run hold commands. Two unknown-identity expectations in `test_merge_approval.py` now expect the new text and still require refusal.
- **Cause:** with my_mac unreachable, five `hc ls --label role=coordinator --json` calls took 9 to 85 ms, and `coordinator.identity()` resolved in 14 ms. The incident's stall didn't recur, and `hc ls` has no local-only switch, so the lookup and its 2 s limit are unchanged.
- Gates `task ci:run` and `task ci:hooks` pass (house-guard suite `all ok`).
- Nothing to try by hand: the message appears only when Herdr is slow to answer.

## Merge Danger

**Door:** two-way. A revert restores the old message.

**Blast Radius:** diagnostic

Which commands the guard allows or refuses doesn't change. The hook goes live in `~/.claude/hooks` at merge.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
