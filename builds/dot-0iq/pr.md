## Summary

Make `coord` and `coordinator-start` work from any shell (dot-0iq).

```diff
 task dot:symlink
+  ~/.local/bin/coordinator-start -> the installed dispatch skill's script
 task doctor
+  fails if the command is missing or runs another copy
```

The link goes through the installed skill, so it follows skill updates. A real file at that path is kept. A machine
without the skill gets a warning, not a failure.

## Try it

Run `task dot:symlink`, then `command -v coordinator-start` in a new shell. `task doctor` shows the launcher line.

## Evidence

- **Before:** nothing created the link, and doctor did not check it.
  **After:** the disposable-home test covers a missing skill, a missing link, a link to another copy, a correct link
  and a real file in the way.
- On a Mac whose link pointed to an older copy, the new check reported it.

Not run on Omarchy. The script has no platform-specific steps.

## Merge Danger

**Door:** two-way. Revert the commit and remove the link.

**Blast Radius:** small. Only the `coordinator-start` link and one doctor check change.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
