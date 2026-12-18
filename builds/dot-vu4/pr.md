## Summary

```diff
 MINIMUM   # the guard's built-in list of docket records
   git_common: docket/approvals, go, hold, build-limit, migrated
+              docket/kept, docket/questions, docket/steps
   data:       approvals
+              signed-approval, pulls, remote, requests.json, sent-back

 read_inventory()   # docket guard paths --json
   validate keys, paths, value patterns   (unchanged)
-  reject the answer if any MINIMUM entry is missing
+  result[key] = live values | MINIMUM
```

Tickets: dot-vu4

The guard always protects every docket record that `docket guard paths --json` reports (docket 0.1.0), not just the records that existed on 15 December. When docket can't answer, the fallback covers the newer records too. When an older docket gives a shorter answer, the guard adds the built-in list to it instead of rejecting it, so docket commands keep working on that machine. The merge guard accepts signed (v2) approval receipts with no change, and a new test proves it.

## Evidence

- **Fallback covers the newer records** (`test_docket_owner.test_fallback_covers_live_records`). With docket failing, writes into each newly added data entry, and into each newly added Git entry (from the main checkout and from a linked worktree), are refused. `touch README.md` passes.
  **Before:** 13 failing subtests at a89237c with only the test applied. **After:** pass.
- **Older docket still works** (`test_docket_owner.test_answer_before_signed_approval`, plus the updated `test_missing_legacy_protections_use_minimum`). The live answer has `signed-approval`, `docket/questions` and `docket/steps` removed. `docket ready` passes. Writes into `signed-approval` and `.git/docket/steps` are refused.
  **Before:** `FAILED (failures=10)`: every docket command was refused with "run task docket:install". **After:** pass.
- **Signed receipts merge unchanged** (`test_merge_approval.test_signed_receipt_verdict`). The stand-in `docket pull show` returns the six-key v1 verdict that a v2 receipt produces, according to docket's `paired_v2_receipt_keeps_exact_six_key_v1_verdict_and_survives_unpair` test at bf6b262. The matching head pin is allowed. A wrong pin and a moved head are refused. This test proves an existing behaviour, so it was never red.
- The live answer from the docket installed on this machine is accepted, and it still covers every built-in entry.
- `nice -n 19 task --concurrency 4 ci:hooks`: `Ran 197 tests ... OK`. `nice -n 19 task --concurrency 4 ci:run`: `All CI checks passed`.

There is no Try it section: nothing a person sees changes. The tests above exercise every behaviour.

## Merge Danger

**Door:** two-way

Revert the commits to restore the previous lists.

**Blast Radius:** guards

The guard now protects more paths, and it accepts a shorter but well-formed answer from docket. That answer still gets the built-in list added, so a shorter answer can't open anything the built-in list covers. A malformed answer still falls back as before. I haven't checked the Mac's docket version, but now that a shorter answer is accepted, the version only matters if the Mac's answer is malformed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
