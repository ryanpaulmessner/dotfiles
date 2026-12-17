## Summary

```diff
- The merge guard required exactly five keys from `docket pull show URL --json`, so docket's
- coming approved_at field (docket-qd0) would have made it refuse every merge.
+ The guard accepts an optional approved_at that is null or an RFC 3339 time with Z or an offset.
+ Any other extra key, or a malformed approved_at, is still refused as an unexpected response.
```

Whether a merge is allowed is unchanged: approved, owner_approved, head equal to the pin, version 1 and the
same URL. The guard never reads approved_at to decide. Docket's change waits for this one to be live.

## Try it

Nothing new to run: the next approved pull request merges exactly as before. Once docket-qd0 is installed,
merges keep working instead of being refused with "Unexpected approval response".

## Evidence

**Before:** all four six-key examples were refused with "Unexpected approval response"; five keys passed.

**After**, the shell guard with stand-in docket records for an approved, pinned pull:

| `approved_at` | Result |
| --- | --- |
| absent (five keys) | allowed |
| `2026-12-17T02:23:59.742972041Z` (docket's format) | allowed |
| `2026-12-17T02:23:59+00:00` | allowed |
| `null` | allowed |
| `2026-12-17T02:23:59` (no offset) | refused: Unexpected approval response |

- Not approved and wrong pin are still refused with their own messages, with or without the field.
- The docket coordinator confirmed docket-qd0 writes version 1 and approved_at as UTC with `Z` or null.
- `task ci:hooks` (188 tests) and `task ci:run` pass.

**Not verified:** a real merge through docket-qd0's output (it ships after this), macOS.

## Merge Danger

**Door:** two-way until docket-qd0 is installed; after that, reverting this refuses every merge.

**Blast Radius:** every `gh pr merge` on this machine once the main checkout syncs. The change only widens
the accepted record by one validated optional key; no registered command changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
