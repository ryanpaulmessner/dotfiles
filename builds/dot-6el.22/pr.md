## Summary

The spelling check read docket's question and step records, which quote owner answers verbatim and carry random hex ids. Publishing the records would have failed the commit hook.

```diff
 .typos.toml  [files] extend-exclude
+  "questions/**"
+  "steps/**"
```

## Try it

Nothing to try by hand: the check is `task ci:run`, which now passes in the main checkout with its unpublished records.

## Evidence

- **Before** (`typos` with the old config over the main checkout's `questions`, `steps` and `notes`): exit 2, six findings, for example a typo inside a quoted owner answer and the `ba` at the end of a step id.
  **After:** the same command exits 0 with no output, and so does `typos .` over the whole main checkout.
- `task ci:run`: `✅ All CI checks passed` in the worktree.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

Typos in question and step records are no longer reported.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
