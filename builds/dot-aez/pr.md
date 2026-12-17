## Summary

Keep build launches and restarts with the coordinator (dot-aez).

```diff
 owner chat runs launch.py
   prepare, fill, start, round, design   refused
-  go, restart                           allowed
+  go, restart                           refused
```

Coordinators, `--help` and quoted ticket text are unaffected.

## Evidence

- **Before:** the hook allowed all 12 restricted cases for `go` and `restart`.
  **After:** all 12 are refused with the existing coordinator-only message.
- `task ci:hooks` passed 183 tests. `task ci:run` passed.

Nothing to try by hand: the tests send inert command text to the hook.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** small. Only sessions with an owner-chat, conflicting or unknown role are affected.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
