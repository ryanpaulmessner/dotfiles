## Summary

The coordinator Stop hook no longer calls a ticket stalled while it holds a live slot grant, so it stops suggesting a hold that dispatch's docs now forbid (skills sk-yrv moved dispatch's go queue onto docket's grants).

```diff
 not_queued(tickets)
   capacity = docket capacity --json      # only when stalled tickets exist
   queued = capacity.waiting tickets
+  for grant in capacity.granted
+    if grant.expires parses with a timezone and is after now (UTC)
+      queued += grant.ticket
   return tickets not in queued           # unreadable capacity → keep all
```

An expired grant, or one whose expiry is missing or unreadable, leaves its ticket stalled: a false reminder is cheaper than a hidden stall. AGENTS.md's stalled-go bullet names grants.

Tickets: dot-4ex

## Evidence

Nothing to try by hand: it changes when a coordinator's Stop hook speaks.

- **Before:** `test_unexpired_grant_is_accounted` reported `demo-1` as stalled; the mixed-grant replay reported `[1..6]` instead of `[1..5]`.
  **After:** both pass; waiting, unreadable-capacity and scope cases pass before and after. Dropping the `expires > now` comparison makes the mixed replay fail, so the test guards expired grants. Stop hook module: 35 tests OK.
- Gates: `task ci:hooks` and `task ci:run` → exit 0.

## Merge Danger

**Door:** two-way

**Blast Radius:** stop hook

Linked live: coordinators' Stop hook changes on merge. It only adds or drops a reminder; it never blocks a tool call.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
