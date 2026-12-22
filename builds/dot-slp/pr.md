## Summary

The guard's built-in list of owner commands matches docket's again. It now includes the build-slot settings commands `capacity set` and `capacity order` from docket-nwi.10. The guard uses this list only when docket's own `guard paths` answer is missing or older.

```diff
 MINIMUM['owner_commands']
-  {'build-limit', 'work-branch'}
+  {'build-limit', 'capacity order', 'capacity set', 'work-branch'}
```

Tickets: dot-slp

## Evidence

Nothing to try by hand. It only changes the built-in fallback list.

- **Before:** `test_capacity_commands_are_built_in` failed. From an answer that omits both commands, the merged list was `['build-limit', 'future act', 'work-branch']`; on fallback it was `['build-limit', 'work-branch']`.
  **After:** both lists include `capacity order` and `capacity set`. `test_docket_owner` passes 48/48.
- `docket capacity --json | python3 -c "print(1)"`, a read, is still allowed.
- Docket's live answer spells these as space-joined strings. `read_pipe()` matches that form.
- Gates at `fd60710`: `task ci:hooks` (219 tests, including the house-guard test) and `task ci:run` pass.

What the build found: this list doesn't stop `docket capacity set 3 | python3 …`, or any owner command piped into a script. That was true before this change, and the same holds for `build-limit` and `go`. Refusing those would be a new guard rule and isn't part of this PR.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** none today. The list matches what docket already reports, so no verdict changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
