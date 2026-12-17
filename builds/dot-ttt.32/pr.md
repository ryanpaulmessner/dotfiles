## Summary

The first backup was a page of commands to paste, and the owner marked it "cannot do: the steps are hard to follow". This replaces it with one guided command that asks before each step and can be stopped and resumed.

```diff
+backup/first-run.sh          # checks restic and rsync, asks before reading private settings
+backup/first_run.py          # eight stages behind a transition table:
+  identify the two drives by label and size -> passphrase -> prepare each drive
+  -> preview -> first backup -> restore a test file from each drive and compare -> offer the 03:30 timer
 backup/routine.py            # interactive diagnostics for the guide; the nightly job is unchanged
 backup/README.md             # first run is now that one command; the rest is troubleshooting
 taskfiles/dotfiles.yml
+  dot:backup-first-run
```

It never runs sudo, never overwrites an existing marker or repository, and refuses to continue from progress that does not match the current config and drives.

## Try it

```sh
backup/first-run.sh
```

The first screen names the tools found and asks whether to read your settings. **No** stops there. **Yes** shows the two drives by label and size. Every later step (passphrase, preparing each drive, preview, backup, restore test, timer) has its own yes/no. Answer no to pause; run the same command to resume. Success ends with two matching restores and the next timer date.

## Evidence

- **Before:** a README of a dozen pasted commands. **After:** one command; the README's first-run section is 12 lines.
- `python3 -B -m unittest discover -s backup`: 23 tests, OK, including resume, stale progress refused, existing repository refused, empty passphrase refused. Scratch drives and repositories only.
- `bash -n` and shellcheck on the entry script; `task ci:run`: `✅ All CI checks passed` on the branch with master merged in. The coordinator read the entry script and the passphrase and drive-preparation code.
- **Not verified:** anything on the real drives, config or vault. No live backup, restore or timer has run; the build stopped at the first consent prompt by agreement. That run is the owner's, and dot-ttt.32 stays open until it reports two matching restores.

## Merge Danger

**Door:** two-way

**Blast Radius:** backups

Merging runs nothing. The guide creates a password file and initializes repositories only after its own prompts.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
