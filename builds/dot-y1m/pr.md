## Summary

Coordinators stop being blocked at the end of a turn for a ticket that's just queued for a build slot. Until docket-nwi.13 lands, `docket stalled --json` can mark a prepared ticket `stalled`, while `docket capacity --json` has it in `waiting`. Every Stop then demanded a launch that docket would refuse. Coordinators got past it only by holding the ticket and releasing the hold by hand. That happened 5 times in skills today, once in dotfiles, and on every stop for docket-bvz.

```diff
 for repo:
   tickets = docket stalled --json  ->  kind == 'stalled'
+  if tickets:
+    queued = docket capacity --json  ->  waiting[].ticket   (same repo)
+    tickets -= queued                                    # unreadable capacity keeps them
```

It's a stopgap that the docket coordinator suggested. It's harmless once nwi.13 makes docket report these tickets as `waiting_for_slot` itself. AGENTS.md's Stop-hook bullet gains one sentence.

Tickets: dot-y1m

## Evidence

Nothing to try by hand. You'd only notice it as a coordinator no longer stopping on queued tickets.

- **Before:** `test_waiting_for_slot_is_accounted` failed. With `demo-1` and `demo-2` both marked stalled and `demo-1` in capacity's `waiting`, the block named both.
  **After:** the block names only `demo-2`.
- `test_unreadable_capacity_keeps_stalled`: if capacity can't be read, the ticket is still flagged.
- `test_partition_stalled_work` now also expects the one capacity read, which happens only when stalled tickets were found. `test_stalled_go` passes 33/33.
- The commit's hooks ran `task ci:run` and passed.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** the Stop hook for repo, initiative and global coordinators. It adds at most one extra `docket capacity` read per repo per Stop, and only when something was flagged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
