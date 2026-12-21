## Summary

Link Mac versions of Herdr's shortcuts and settings on macOS. The tracked files are for Omarchy, so linking them on a Mac would have replaced its Cmd shortcuts and selected a theme it doesn't have.

```diff
 config/herdr-app/
   keys.json              # Omarchy
+  keys.mac.json          # macOS links this as keys.json
   settings.json          # Omarchy
+  settings.mac.json      # macOS links this as settings.json
 scripts/config-files.sh link
+  on macOS, use name.mac.json when it exists
+  on macOS, replace an old whole-folder copy or leader mod link with a real directory
```

Tickets: dot-d8g

## Try it

On a Mac, run `bash scripts/config-files.sh plan`. It lists `keys.mac.json` and `settings.mac.json` as sources and changes nothing.

## Evidence

- **Before:** `task doctor` on macOS failed its config file check, and the link action stopped at the old `copy` mod folder link.
- **After:** `python3 -B scripts/test-herdr-mac.py` passes in a scratch home. It covers the plan, Mac sources, the old mod link, backups, preserved app state, refusal of an unexpected link, and a no-op second run.
- **Not verified:** `scripts/test-herdr-symlink.py` was updated for the new files but needs an Omarchy machine to run.

## Merge Danger

**Door:** two-way

**Blast Radius:** config

Merging changes no live Herdr file. The link action, run later by the owner, backs up every file it replaces.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
