## Summary

The guard's built-in list of docket's Git-side records now includes `docket/jev`. If `docket guard paths` fails or an older docket leaves `docket/jev` out, writes there are still refused.

```diff
 MINIMUM = {
-    'git_common': {'docket/approvals', 'docket/go', 'docket/hold', 'docket/build-limit', …
+    'git_common': {'docket/approvals', 'docket/go', 'docket/hold', 'docket/jev', 'docket/build-limit', …
```

Tickets: dot-j59

## Evidence

Nothing to try by hand: you'd only notice it if docket's answer were missing.

- **Before:** `test_jev_record_is_built_in` failed all 3 refusals. `touch .git/docket/jev` exited 0 when the answer omitted it, when the guard fell back to its built-in list, and from a linked worktree.
  **After:** all 3 are refused. `test_docket_owner` passes 55 tests.
- With this change, the live `docket guard paths --json` and the built-in list agree on `git_common`, `checkout`, `owner_flags` and `owner_ui_send`. The built-in list's `data` has one extra, harmless entry. 12 owner commands are missing from the built-in list (filed separately).
- Gates at `a3ed1e6`: `task ci:hooks` (234 tests) and `task ci:run` pass.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** only writes under `.git/docket/jev`. Nothing changes while docket's live answer already lists it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
