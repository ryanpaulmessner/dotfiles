## Summary

Let the macOS link action work when `~/.config/ghostty` or `~/.config/tmux` is still a whole-folder link to this checkout. #17 added the Mac Herdr files, but the action stopped at those older links before changing anything.

```diff
 on(link or check a file)
+  if macOS, under ghostty or tmux, through a folder link, and already this checkout's file
+    accept it
   if a parent folder is a link
     stop
```

Tickets: dot-d8g

## Try it

On a Mac, run `bash scripts/config-files.sh check`. It no longer stops at a Ghostty or tmux folder link to this checkout.

## Evidence

- **Before:** `bash scripts/config-files.sh link` in a scratch home with these folder links exits 1 with "Migrate directory link … first".
- **After:** `link` and `check` both succeed in a scratch copy of a Mac's real layout. `python3 -B scripts/test-herdr-mac.py` passes and now covers accepted links and refusal of folder links elsewhere.
- **Not verified:** the Omarchy test was not run because it needs an Omarchy machine.

## Merge Danger

**Door:** two-way

**Blast Radius:** config

Merging changes no live file. Omarchy behavior is unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
