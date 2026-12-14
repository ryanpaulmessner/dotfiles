## Summary

Herdr, Ghostty and tmux configs are linked file by file instead of as whole folders, so the tools' own runtime state stops landing in the repo. One command moves this machine over while Herdr stays open.

```diff
+scripts/config-files.sh      # plan | migrate | link | check
+  herdr-app: one link per tracked file (keys, settings, notes, the copy and leader mods)
+  ghostty:   house.conf linked; the entry file is a copy on Omarchy (its refresh would write through a link)
+  tmux:      our config linked as dotfiles.conf; a two-line stock wrapper copied as tmux.conf
+  herdr-core and the unused herdr multiplexer: not managed
 taskfiles/dotfiles.yml
+  dot:plan                   # list what is managed, change nothing
+  dot:migrate-links          # Omarchy: swap the old folder links for real folders, link files, verify
   dot:symlink                # runs the file step first; folder loop skips these tools on every platform
-    "Close Herdr before linking" guard and the rsync of app state into the repo
-config/herdr/config.toml     # the unused multiplexer's config
-six nested .gitignore files that hid runtime state
+docs/config-links.md         # the short owner guide
 Taskfile.dist.yml            # doctor checks the managed files
```

## Try it

After merge, in the main checkout, with Herdr open:

```sh
task dot:migrate-links
```

Expect a list of what it found (the old `ghostty`, `tmux`, `copy` and `leader` links), a `Backups:` path under `~/.config/config-links.*`, then `Herdr, Ghostty and tmux files verified.` A second run prints `Everything matches; nothing to do.` Then press Ctrl+S and look for the LEADER bar, and change and restore one Herdr setting. If it stops, it names the path; nothing has been half-moved.

## Evidence

- **Before:** `~/.config/ghostty` and `~/.config/tmux` are links to repo folders, and the two mods are links inside the app's folder, so plugin and local state appear in `git status` unless ignored.
  **After (scratch HOME, real Task command):** real folders, per-file links, snapshots and old links kept in one backup folder.
- `python3 scripts/test-herdr-symlink.py`: `PASS: migration task, unexpected links, no-op rerun, live terminal files, plan, live socket round trip, old mod links, backups, state, repeat link, refresh, drift detection, Settings write-through`. The test reads both tools' configs continuously during the swap (no moment with a missing folder) and checks the app folder and socket are the same inodes afterwards.
- The coordinator read the helper, compared its expectations with this machine's current layout (read-only: both folder links and both mod links are the known old ones; `herdr` is a real folder and is left alone), and re-ran the test and `task ci:run`: `✅ All CI checks passed`.
- **Not verified:** the migration on the live machine (that is the Try it step); a real Settings save in the Herdr window (simulated); macOS, where files are linked directly and the migrate command refuses to run.

## Merge Danger

**Door:** one-way

**Blast Radius:** terminal

Merging changes nothing by itself. Running the migration swaps live config folders; it uses atomic exchange and keeps backups, but returning to folder links would be manual. Old untracked files left in `config/ghostty` and `config/tmux` lose their ignore rules and will show in `git status`: do not stage them.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
