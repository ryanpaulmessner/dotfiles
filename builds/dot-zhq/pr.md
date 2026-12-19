## Summary

`task doctor` prints only its results. Before, Task echoed the doctor task's whole 170-line shell script before the checks ran.

```diff
 doctor:
   desc: Verify system prerequisites and dotfiles health
+  silent: true
   cmds:
```

Tickets: dot-zhq

## Try it

After merge, run `task doctor` in `~/dev/dotfiles`. The first line should be `🔍 Dotfiles Health Check`, with no `task: [doctor] echo …` script above it.

## Evidence

- **Before:**
  ```
  task: [doctor] echo "🔍 Dotfiles Health Check"
  echo "========================"
  echo ""

  # Track failures
  ```
  **After:**
  ```
  🔍 Dotfiles Health Check
  ========================

  📋 Platform Check
    ✅ Omarchy detected
  ```
- The results section is byte-identical before and after. The exit status is unchanged. With `docket` removed from `PATH`, doctor still reports `❌ docket: NOT FOUND` and exits non-zero.
- Gate at `da1d43c`: `task ci:run` passes.

## Merge Danger

**Door:** two-way. Revert the line.

**Blast Radius:** only `task doctor`'s terminal output.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
