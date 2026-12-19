## Summary

When docket answers that a pull is blocked by open tickets, the merge refusal now names them. Before, it told the agent to check its docket install. Nothing newly allowed.

```diff
 require_approval(url, pin)
   record = docket pull show URL --json
+  if reason == blocked:
+    require blockers (non-empty list of printable ticket IDs), approved false, approved_at null
+    refuse: "<url> is blocked. Close or resolve the blocking tickets: a-1, b-2. Then retry with a fresh pin."
   ...owner_approved, records_only, approval_carried as before
```

Docket's `blocked` reason comes from docket-p9m.10 (docket PR 422).

Tickets: dot-27g.1

## Evidence

Nothing to try by hand: it needs a pull with an open blocker.

- **Before:** a blocked answer was refused with `Unexpected approval response for … Check the installed docket version`.
  **After:** the refusal is `… is blocked. Close or resolve the blocking tickets: a-1, b-2. Then retry with a fresh pin.`
- Still refused as unexpected:
  - a blocked answer with `approved: true` or a non-null `approved_at`;
  - empty or non-string `blockers`;
  - `blockers` alongside any other reason.
- An unavailable answer (exit 1) keeps the "could not read" refusal. The three accepted reasons are unchanged, and `test_merge_approval` passes 40 tests.
- Gates at `774f375`: `task ci:hooks` and `task ci:run` pass.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** only the refusal wording for blocked pulls in every agent merge.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
