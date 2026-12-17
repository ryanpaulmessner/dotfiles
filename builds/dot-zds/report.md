# dot-zds — ready for coordinator verification

Branch `fix/dot-zds-backup-guide-setting-message`:
- `f51faa2ad2157eae7ba5917ebd1bf7123a13f17b` — setting guidance, confirmed default, bounded home diagnostics, tests and README.
- `b795caf793a034c1bc9bee9fcd9f0ea2aa338883` — recheck config identity, explain password folder failures, restrict item advice to backup errors.

The guide names the invalid key without echoing its value. It can replace a placeholder with the path to `passphrase` beside the private config after consent. It hashes the updated bytes for resume. Restic backup errors show up to five distinct names across drives in the guide only. Logs still count every error.

## Try it

From this worktree, run `python3 -B -m unittest discover -s backup -p test_first_run.py -v`. Expect the consent, permissions, resume and unreadable tests to pass. They use temporary homes and fake drives/tools, not the live guide settings. CLI only: no preview unit, owner, URL, database, seed, walkthrough or recording. No Herdr terminals started.

Actual scratch output excerpts (answers `y y 1 y n`):

```text
password_file is a placeholder. Use an absolute file path under home, outside both vault folders.
Save password_file as a file named passphrase beside config.toml? [y/N]
```

```text
Create the private password file and save setup progress? [y/N] Private password file ready (0600).
```

One mode-000 directory, fake restic reports it twice per drive (answers `y 1 y y y y`):

```text
Drive 2, home: failed (restic-backup-exit-3).
Check access to '/tmp/tmplg3ua7qz/home/denied-0' as your regular user.
If these items should belong to you, use sudo to take ownership. To skip them instead, add their paths relative to home to exclude in config.toml. Changing config.toml starts a new setup record; inspect existing repositories first.
```

## Review against 6288f30612ddc7ecf82e7392dbaebb19829c0ee1

- Standards: existing stage machine and job boundaries retained. No open findings.
- Spec: red first for placeholder, invalid home paths and unreadable list. Review found an invalid password parent still gave FileExistsError; fixed and tested. Six denied directories yield five distinct names once, no paths in logs and `unreadable=12` per drive. No open acceptance gaps.
- Risk: fixed same-content config replacement during prompt by rechecking identity before atomic rename. Scratch probe replaced the inode during consent; output `The private config changed. Restart the guide.` and the replacement survived. Both locks held during setup. Refuses ambiguous TOML edits. Restricted access advice to backup errors, not repository checks. No critical or important findings open.

## Final gates

```text
python3 -B -m unittest discover -s backup
Ran 30 tests in 5.345s
OK
task ci:run
✅ All CI checks passed
```

Main checkout `docket check`: `{"valid":true,"errors":[]}`. Commit hooks passed including gitleaks and CI; worktree docket hook warned about existing Go/backlog state. `git diff --check` clean. Pre-existing untracked `.pi/` untouched.

## Limits and next steps

No live backup, private data, timer, installed copy, or real restic run tested. Paths depend on restic supplying JSON `item` fields. Changing exclusions still changes the receipt hash; the guide will not adopt unknown repositories. No change to the backup selection or safety rules. **No need to rerun `task dot:backup-enable` for these guide fixes**: the guide imports the checkout's routine.py. Reinstall only to pick up revised failure labels in the scheduled copy. Ticket in progress; coordinator owns closure and publication.
