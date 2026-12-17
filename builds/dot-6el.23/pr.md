## Summary

Pull request 59 removed the ignore files under `config/`, so the old folder links' leftovers in the main checkout (tmux plugin checkouts, two generated Herdr mod files) started failing the spelling, shell and format checks, and with them the commit hook. This makes the gate pass before migration and has the migration clear the leftovers out.

```diff
 .gitignore
+  /config/tmux/plugins/
+  /config/herdr-app/mods/copy/gpui-kit.d.ts
+  /config/herdr-app/mods/leader/gpui-kit.d.ts          # third-party leftovers, until migration
 scripts/config-files.sh  (migrate)
+  after the files verify: move untracked files (ignored ones too) found under config/ghostty, config/tmux
+  and the copy and leader mods into <backup>/leftovers/, printing each one
+  only when an identical, independent copy exists in the real folder; otherwise stop and leave it
 docs/config-links.md     # says so
```

Nothing is deleted and tracked files are never touched (the list comes from Git).

## Try it

After merge, in the main checkout with Herdr open:

```sh
task dot:migrate-links
```

Besides the output described in pull request 59 you will see 18 `Moved config/... to .../leftovers/...` lines: the four generated files in the two mods, and 14 tmux plugin checkouts (extrakto, tmux-battery, tmux-better-mouse-mode, tmux-copycat, tmux-ff, tmux-mode-indicator, tmux-online-status, tmux-open-nvim, tmux-prefix-highlight, tmux-sensible, tmux-sessionist, tmux-thumbs, tmux-yank, tpm). Your real `~/.config/tmux/plugins` keeps its copies. A second run prints `Everything matches; nothing to do.`

## Evidence

- **Before:** `task ci:run` in the main checkout fails (41 spelling findings in plugin sources, plus shell lint and format failures).
  **After:** with this `.gitignore` laid read-only over the unmodified main checkout, typos, shellcheck and dprint all pass. Full CI passes before and after migrating a scratch clone holding the same 18 leftovers.
- `python3 scripts/test-herdr-symlink.py`: `PASS: migration task, plugin spelling, verified leftovers, rerun, unexpected links, no-op rerun, ...`; the new cases failed first. `task ci:run`: `✅ All CI checks passed`. Both re-run by the coordinator, who read the diff.
- **Not verified:** the migration on the live machine (the Try it step); macOS (the migrate command is Omarchy-only).

## Merge Danger

**Door:** two-way

**Blast Radius:** terminal

Merging changes only what Git ignores. The move happens when you run the migration, needs the backup folder on the same filesystem as the checkout, and stops without moving if it is not.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
