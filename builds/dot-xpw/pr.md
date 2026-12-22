## Summary

```diff
 read_inventory()   # `docket guard paths --json`
-  keys must equal today's set, else fall back
+  keys must equal today's set, or docket-sh3.7's set:
+    legacy_git_common  -> treated as git_common (topped up with MINIMUM, as today)
+    owner_records      -> must be <data_root>/records
+    owner_record_names -> validated like the other name lists
+  anything else still falls back
 MINIMUM['data']
-  approvals signed-approval pulls remote requests.json sent-back
+  approvals signed-approval pulls remote requests.json sent-back records
```

Tickets: dot-xpw

docket-sh3.7 moves owner records (Go marks, holds, approvals, questions and steps) to `<XDG_DATA_HOME>/docket/records/<repo>-<key>/`, and renames keys in `docket guard paths --json`. Today the guard rejects that answer and falls back. On fallback it protects no records folder and refuses every docket command. This change has to merge, and docket's hooks run from the repo, before docket installs sh3.7.

## Evidence

- **Before:** the three new tests fail with `FAILED (failures=23)`. The new answer fell back; `docket ready` was refused; writes into the records folder were allowed, both live and on fallback.
  **After:** `test_docket_owner` runs 41 tests, OK. All 38 existing tests pass unchanged, so the old answer behaves as before.
- Rejected answers still fall back. Tested cases: both `git_common` and `legacy_git_common`, an extra or missing key, `owner_records` not equal to `<data_root>/records` (another folder, a trailing `/`, a relative path, null or a list), and bad `owner_record_names` (`../escape`, `go/..`, a string or a number).
- With the sh3.7 build's own `docket` first on PATH and scratch XDG folders:
  ```text
  inventory fell back: False
  refused: <data>/docket/records/dotfiles-abc123/go
  refused: <data>/docket/records/dotfiles-abc123/go/demo-1
  allowed: /tmp/README.md
  shell hook exit 2 : touch <data>/docket/records/dotfiles-abc123/go
  shell hook exit 0 : docket ready
  ```
- `task ci:hooks` (200 tests) and `task ci:run` pass at 07b53a9.

There is no Try it section: with today's docket nothing behaves differently, except that `<data_root>/records` is now also protected.

## Merge Danger

**Door:** two-way

**Blast Radius:** agent guards

Every Claude and pi session uses this guard as soon as it merges, because the hooks run from the main checkout. It only tightens. The skills side (house-guard, sk-em2) calls the unchanged `file_write` interface.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
