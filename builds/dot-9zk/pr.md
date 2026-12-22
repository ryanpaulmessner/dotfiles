## Summary

```text
agents/pi/settings.json        # owned: defaultModel, defaultProvider, theme, quietStartup, collapseChangelog
scripts/pi-settings.py         # merge into ~/.pi/agent/settings.json; --check for doctor
task pi:settings               # also run by dot:install and dot:sync, after :claude:hooks
task doctor -> "Pi settings"   # reports drift by key name
```

```text
~/.pi/agent/settings.json after task pi:settings
  owned keys            set from agents/pi/settings.json
  packages              kept      (dot-wzh, waits on skills' Pi spec)
  lastChangelogVersion  kept      (Pi's own state)
  extensionChangelog... kept
  unknown keys          kept
  nothing changed       file not rewritten
  mode                  0600, atomic replace
```

Tickets: dot-9zk

Part of skills map sk-52z, the Pi harness setup. Pi's harness settings now live in dotfiles, so a rebuilt machine gets the same Pi and changes go through a pull request.

## Try it

From the main checkout after merge:

```sh
task pi:settings
python3 scripts/pi-settings.py --check
```

Both should print `Pi settings: current`: the tracked values are today's, so nothing on this desktop changes and the file isn't rewritten.

## Evidence

- **Tests:** `scripts/test_pi_settings.py` runs 9 tests, OK, in `ci:run`. They cover:
  - a new file (owned keys only, 0600)
  - other keys kept by value
  - no rewrite when values match (bytes, mtime and inode)
  - invalid JSON and non-objects refused with the file unchanged
  - drift named by key, with `packages` and Pi's state never counted
  - `~/.pi/agent` absent: one skip line
- **Mutation:** making the script always save fails `test_matching_values_do_not_rewrite_the_file`.
- **Dry run on a copy of today's live file** (temporary HOME): `Pi settings: current`, `--check` exit 0, no key changed. The live file was only read.
- **No new link:** `task dot:plan` on the branch lists no `pi` or `agents` entry.
- **Gates:** `ci:run` and `ci:fmt:check` pass at 9f770ee.

## Merge Danger

**Door:** two-way

**Blast Radius:** Pi settings

Nothing changes until `task pi:settings`, `install` or `sync` runs, and today's values match. Accepted risk: the merge reads, then replaces the file. A settings write Pi makes in that millisecond window, during install, sync or a manual run, would be lost.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
