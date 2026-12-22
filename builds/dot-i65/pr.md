## Summary

The merge guard accepts docket's carried approval. If the only commits since your Approve are clean merges of the base branch, docket answers `approval_carried`, and the guard lets the pinned merge through without a fresh Approve. Docket's merge-strategy spec (decision 22, docket-p9m.8) defines the answer.

```diff
 require_approval(url, pin)
   record = docket pull show URL --json
+  if reason == approval_carried:
+    require approved_head: 40 lowercase hex (the head you approved)
   exact keys (approved_head only with approval_carried), version 1, pull == url, valid approved_at
-  approved is true and reason in {owner_approved, records_only}
+  approved is true and reason in {owner_approved, records_only, approval_carried}
   head == --match-head-commit pin          # unchanged: the pin binds the current head
```

AGENTS.md and the `~/dev` AGENTS.md say a changed head needs fresh approval unless docket answers `approval_carried`. Skills' close-out script gets the same reason in sk-czw, which merges after this.

Tickets: dot-i65

## Evidence

Nothing to try by hand yet. A carried approval needs a PR that has had a base-branch merge since your Approve.

- **Before:** a valid carried answer was refused with `Unexpected approval response` (exit 2).
  **After:** the guard allows it. It still refuses each of these:
  - `approved: false`
  - a current head that differs from the pin
  - a missing or malformed `approved_head`
  - `approved_head` alongside any other reason
- `owner_approved` and `records_only` behave exactly as before; `test_merge_approval` passes 35/35.
- The answer shape matches docket's `crates/docket-cli/src/pull.rs` and its receipt test.
- Gates at `09b0255`: `task ci:hooks` (242 tests and the house-guard test) and `task ci:run` pass.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** every merge by Claude Code, pi and agy builds.
- It widens what's accepted by one reason, which docket alone decides.
- A bug in docket's clean-merge check would let a merge through without your fresh Approve.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
