## Summary

The factory blueprint draft is a checklist the coordinator follows by hand (owner choice A, dot-q-6ce5f156a051ac2f). Two of its rules disagreed with how dispatch works. Only `builds/dot-dev/blueprint-draft.yaml` changes.

```diff
 select
-  propose builds whose files do not overlap
-  scope approved by a go mark OR an accepted question
+  require effective Go (direct or inherited) from `docket ready --go --json`
+  an answered question settles scope, never replaces Go
+  select only IDs in `next` from `docket capacity --json`
+  launch in parallel even when files overlap
 prepare
+  name running siblings in each brief
+  recheck Go and `next` before each launch; reread capacity after
 publish
-  combine parallel builds into one PR when they would conflict
+  combine only when they cannot merge separately
```

## Evidence

- **Before:** the draft vetoed overlapping builds and let an answered question stand in for Go.
  **After:** `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" builds/dot-dev/blueprint-draft.yaml` exits 0; `task ci:run` passes (`✅ All CI checks passed`), re-run by the coordinator on b108739.
- Nothing to try: nothing reads this file. The trial is the coordinator recording five real dispatch decisions against it in `builds/dot-dev/loop.md`; one is recorded so far, so dot-dev stays open after this merges.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

A description file with no reader.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
