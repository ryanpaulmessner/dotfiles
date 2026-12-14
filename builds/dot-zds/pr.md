## Summary

```diff
- A bad private setting stopped the backup guide with "Check your settings and mounts: unsafe-home-config."
+ The guide names the setting (unlocked, cipher, password_file or exclude) and says what a valid value is.
+ It never prints the setting's value.
+ A password_file still holding its placeholder gets an offer: save it as "passphrase" beside config.toml.
- Unreadable home items stopped the preview with only a count.
+ The guide lists up to five unreadable items in the terminal and names the two ways out:
+ take ownership with sudo, or add the path to exclude. The log still holds counts only.
```

## Try it

Do not rerun the real guide to try this: your backup is set up and verified. From a checkout of this
branch the scratch tests exercise it with temporary homes and fake drives:

```
python3 -B -m unittest discover -s backup -p test_first_run.py -v
```

What the guide now prints for a placeholder:

```
password_file is a placeholder. Use an absolute file path under home, outside both vault folders.
Save password_file as a file named passphrase beside config.toml? [y/N]
```

and for an unreadable directory:

```
Drive 2, home: failed (restic-backup-exit-3).
Check access to '<scratch home>/denied-0' as your regular user.
If these items should belong to you, use sudo to take ownership. To skip them instead, add their paths
relative to home to exclude in config.toml. Changing config.toml starts a new setup record; inspect
existing repositories first.
```

## Evidence

**Before:** on the owner's first run the guide stopped twice with messages that named neither the
setting nor the item, and he could not continue alone.

**After:**

- `python3 -B -m unittest discover -s backup`: 30 tests, OK (rerun by the coordinator in the build worktree).
  New cases: placeholder with consent and refusal, invalid unlocked and cipher, password folder failures,
  config replaced during the prompt, six unreadable directories (five shown, all counted, none in the log).
- `task ci:run`: all checks passed.

**Not verified:** the real guide, real restic output, the live backup and the timer. The item list depends
on restic's JSON error lines carrying an `item` field; the scratch runs use a fake restic.

## Merge Danger

**Door:** two-way. Reverting restores the old messages.

**Blast Radius:** the first-run guide only. The nightly job runs an installed copy of `routine.py`, which this
merge does not touch; the copy picks up the clearer failure labels only if `task dot:backup-enable` is rerun,
and nothing requires that. What gets backed up and what counts as a safe setting are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
