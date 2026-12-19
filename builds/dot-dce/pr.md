## Summary

Agents can no longer move or delete a folder that contains docket's records. That covers docket's data folder (`~/.local/share/docket`), any folder above it, a configured repo's `.git`, and `.git/docket`. Before, the guard protected the record stores themselves but not the folders holding them, so one `rm -rf` or `mv` of the data folder would have lost every approval and record. Pi's guard already refused this since skills PR 219.

```diff
 writes(words)
+  removed = removals(words)          # rm/rmdir/unlink/shred operands, mv sources (not its destination),
+                                     # find -delete start points; nothing after a git word
   for each output word:
     check approval and data paths    # unchanged: at or inside a store
+    if word is removed and is an existing folder:
+      refuse if it is, or contains, the data root or a configured repo's git docket store
```

cp's destination parsing moved into `copy_destination()`, shared by cp and mv, with no change to how cp is checked.

Tickets: dot-dce

## Evidence

Nothing to try by hand. Running the commands for real would delete your records, so the tests use a scratch home, XDG folders and Git repos.

- **Before:** all the refused cases below failed (`0 != 2`), and 8 of 9 fallback cases failed. These were checked against the live hook earlier today:
  - `mv ~/.local/share/docket /tmp/x`, `mv --target-directory=/tmp/x ~/.local/share/docket` and `mv ~/.local/share /tmp/x`
  - `mv <repo>/.git /tmp/x` and `mv <repo>/.git/docket /tmp/x`
  - `/usr/bin/rm -rf ~/.local/share/docket`
- **After:** all refused, also when docket's `guard paths` answer is missing (built-in list).
  - Still allowed: `mv /tmp/a /tmp/b`, moving a sibling folder with no docket data, `cp -r <data root> /tmp/x`, `ls`, `git rm -r --cached .`, `mv src/a.py .`.
  - Still refused as before: `rm -rf <data root>/records`.
- Coordinator probe: a `git` command earlier in the same command line (`git status && mv <data root> /tmp/x`) doesn't skip the check.
- Gates at `f706f24`: `task ci:hooks` (230 tests and the house-guard test) and `task ci:run` pass.

Behaviour changes to know:

- `rm -rf .` and `find . -name x -delete` at a configured repo's root are now refused, since the root holds `.git/docket`. Pi already refuses these.
- If docket's config can't be read, the guard protects the repo the target sits in, rather than refusing every folder removal.
- Removing a folder now looks up the configured repos. That lookup is cached for each guard run. If git is slow, a folder removal can be refused with the "git did not answer" message.

Not covered here (pre-existing): `trash <data root>` passes because `trash` isn't a known writer, and so do globs and unset variables such as `rm -rf ~/.local/*` and `rm -rf "$D"`. `trash` is filed separately.

## Merge Danger

**Door:** two-way. Revert the commits.

**Blast Radius:** every Claude Code shell command that removes or moves a folder. It only adds refusals. The likeliest surprise is a refused `rm -rf .` at a repo root.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
