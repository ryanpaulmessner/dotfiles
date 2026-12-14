## Summary

Removes the planning documents the owner said can all go, and one stale table that pointed at a removed plugin.

```diff
-docs/ROADMAP.md                   # 942 lines of old plans
-docs/ghostty-integration-plan.md  # finished long ago
 KEYBINDINGS.md
-  vim-test table                  # the plugin is no longer installed
```

`docs/README.md` keeps the short history index and the archive link from pull request 55; it no longer links to either deleted file.

## Try it

Open `docs/README.md` and follow its links: none is broken, and the archived session notes are still reachable.

## Evidence

- **Before:** `docs/` carried two plan files nobody maintains. **After:** both gone; work is tracked in docket.
- Rendered relative-link check over README, AGENTS.md, installer/README.md, KEYBINDINGS.md and docs/ on the merged tree: 43 files, 27 links, 0 missing. A tracked-file search finds no Markdown or HTML link to either deleted file.
- `task dot:leaks`: no leaks. `task ci:run`: `✅ All CI checks passed` on the branch with master merged in.

## Merge Danger

**Door:** two-way

**Blast Radius:** docs

The old roadmap text remains only in Git history.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
