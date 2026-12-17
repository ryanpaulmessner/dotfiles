# dot-6el.9 round 4 — one command

**Try it after integration:** In the updated main checkout, keep Herdr open and run `task dot:migrate-links`. Expect the planned changes, a backup path if needed, and “Herdr, Ghostty and tmux files verified.” A repeat says “Everything matches; nothing to do.” Press Ctrl+S to see the LEADER bar, then change and restore one setting. `docs/config-links.md` now contains only that short guide and backup information.

## Changes

- `1ab05bf3749418c5b455e487b9821dbb4d8ca9f3` adds `task dot:migrate-links` → `bash scripts/config-files.sh migrate`, tests and docs.
- At round start `origin/master` was already included. It advanced during implementation; `7bdec5d1965865d84011a27c6acfd61a43851c48` merged `16e10d002aed2370fd4f0031a2f3f53bd8bf986e` (#55–57) without conflicts. Ancestry and `git diff --check origin/master...HEAD` passed. No push. Only the pre-existing `.pi/` is untracked.

The Omarchy migration checks paths before writing. It accepts the expected old directory links into this checkout, preserves a real stock herdr directory, and saves the retired multiplexer link if present. Unexpected layouts stop with a path-specific explanation. It prints the planned changes, stages full Ghostty and tmux directories on the same filesystem, and exchanges them without unlinking first. Both old mod links and existing files use atomic exchange too. It then checks file targets and copy contents. Backups share one private `~/.config/config-links.*` directory per run, created only when needed. The app directory and socket stay in place. Each exchange is atomic, not the whole migration. There is no non-atomic fallback.

The helper doesn't delete old untracked files from the source checkout. If previous directory links left local overrides or plugin data there, do not stage them. The migration preserves copies in the real directories and their snapshots.

## Evidence

The new scratch-HOME test initially failed with `task` exit 200 (missing task). After implementation and again after merging, `python3 scripts/test-herdr-symlink.py` ran the actual Task command in a disposable checkout and printed:

```
PASS: migration task, unexpected links, no-op rerun, live terminal files, plan, live socket round trip, old mod links, backups, state, repeat link, refresh, drift detection, Settings write-through
```

Tests rejected unexpected links before backup or mutation, continuously read both tools' configs and local files plus app settings/keys/mods during the migration, checked unchanged app/socket inodes and a socket round trip, verified snapshots, stale link retirement, stock config preservation, and no second backup. `task dot:plan` matches round 3: two skips, seven app links, Ghostty house link and entry copy, tmux config link and wrapper copy. `task --list` exposes the new task. Shellcheck, hooks and `docket check` passed (five existing stale marks and one inactive claim warning). Final standalone `task ci:run` tail:

```
Ran 14 tests in 5.779s

OK
....
----------------------------------------------------------------------
Ran 23 tests in 6.699s

OK
✅ All CI checks passed
```

No live migration or GUI test, no app/core interruption and no full symlink/install/sync task. Settings write-through was simulated, not a GUI save. macOS was not tested; the migration command is Omarchy-only.