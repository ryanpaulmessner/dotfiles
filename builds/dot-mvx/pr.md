## Summary

```diff
 docket-owner.py   # one hook run
   read_inventory(): docket guard paths --json
-    timeout 2 s
+    timeout PATHS_LIMIT = 4 s   (still once per run: inventory() is cached)
   shell_tree(): shfmt -ln bash, then zsh
-    timeout 1 s per dialect
+    one PARSER_LIMIT = 3 s deadline shared by every parse in the run
   timeout, missing tool or failed parse -> refuse (unchanged)
```

Tickets: dot-mvx

The guards refused a legitimate command once in three commit-time runs of skills' house-guard test. Reproduced: the refusal comes from the 2-second limit on `docket guard paths`, because docket starts through a mise shim. The shell parser only runs after that query has failed, and its 1-second limit is the next step on the same path. Both limits are raised within the hook's 15-second budget. The guard still fails closed.

## Evidence

- **Reproduction before the fix** (real hook, `docket dep rm docket-dnc.11 docket-dnc.17`):
  - stand-in docket sleeping 2.2 s → `BLOCKED: Check docket guard paths --json ...`
  - stand-in shfmt sleeping 1.2 s → allowed, because shfmt isn't reached when docket answers
- **Tests, before → after:**
  - `test_slow_paths_query` (docket slow but answering) and `test_slow_parser` (shfmt slow but answering): FAIL → ok.
  - Hang and missing at both points, and shfmt failing both dialects: refused before and after.
  - `test_parser_dialects_share_one_limit` fails if the limit is made per dialect (mutation check).
- **Worst case:** with docket and shfmt both hanging, the hook refused after 7.04 s and left no child processes.
- **Load:** `task ci:house-guard:test` passed 10 of 10 in a row with a `ci:hooks` loop running alongside.
- **Gates:** `ci:hooks` (206 tests plus house-guard `all ok`) and `ci:run` pass at 4497d1d.

There is no Try it section: nothing changes except fewer false refusals under load.

## Merge Danger

**Door:** two-way

**Blast Radius:** agent guards

A real outage now takes up to 4 s for docket and 3 s for shfmt before refusing, instead of 2 s and 1 s. Nothing new is allowed. The hooks run from the main checkout, so every Claude and pi session uses this from merge.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
