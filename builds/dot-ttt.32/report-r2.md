# dot-ttt.32 · guided first backup

Built and committed locally on `feat/dot-ttt.32-guided-first-run`. Nothing published. Leave the ticket in progress pending the owner's actual backup and summary.

- `bbca080` adds `backup/first-run.sh`, the Python stages and scratch tests, the task wrapper, private interactive diagnostics and the shorter `backup/README.md`.
- `3f77570` puts the stages behind a pure transition table and rejects stale progress before it can skip a restore.

## Try it

From the repository root on Omarchy:

```sh
backup/first-run.sh
```

The first screen checks restic and rsync. On this machine it offers to read settings and identify mounted drives. Answer **no** to stop there, or **yes** to check the private config and see the drive labels and sizes. If the guide reports a missing tool, run its one install command yourself and retry. The script never runs sudo. It asks separately before setting up drives, previewing, copying, restoring and enabling the timer. On success look for two matching restores and the next timer date. The equivalent task is `task dot:backup-first-run` (checked with `task --dry dot:backup-first-run`).

Terminal-only. No server, unit for preview, database, browser, seeding, URL, walkthrough or video. No child terminals to clean up.

## Verification and remaining work

`bash -n backup/first-run.sh`, `shellcheck backup/first-run.sh`, `git diff --check` and `docket check` passed. Docket still warns about five unrelated stale go marks. The worktree has the pre-existing untracked `.pi/` only. The commit hooks also reported no secret leaks. Final gate:

```text
$ python3 -B -m unittest discover -s backup
.......................
Ran 23 tests in 4.252s
OK
$ task ci:run
7 OK; 7 OK; 3 OK; 8 OK; 23 OK; 14 OK; 23 OK
✅ All CI checks passed
```

The live consent stop was agreed with t16s because restic is already installed. No owner config, secret, vault or backup drive inspected. No live job, notification, systemd change or real repository initialization. Owner still needs to run the guide, resolve any access failures, review the home exclusions and actual summary, and confirm the timer. Checkpoint files under the routine-backup state directory record the two full checks and byte comparisons. They apply to the exact config and initialized repositories. If interrupted during initialization before a receipt exists, the guide refuses to adopt that marker/repository; inspect the drive rather than deleting anything.

## Standards

Important, fixed: the initial `first_run.py:guide` sequenced stages imperatively. `step(done, order)` now declares guards and returns effects, with only successful actions advancing. The shell entry keeps the wizard's progress and explicit confirmation pattern; Python shares the existing TOML, mount checks and runner rather than duplicating backup logic or bringing in browser and .env helpers. No open findings. Declined: unrelated dotfiles.

## Spec

Fixed during implementation: the raw job log was hard to follow and omitted the unreadable home item. The interactive summary now shows counts, space and verification; the first restic error item appears only on the guide console. The test suite checks that logs and unattended output remain private. The restore drill uses `restic dump latest` into memory and compares the whole generated test file, not an owner file. The README retains the manual drill. No open implementation findings. Declined: actual owner backup and timer acceptance, outside build authorization.

## Risk

Important, fixed: removing the backup receipt while retaining both restore receipts let a new backup reuse stale restores. `test_stale_restore_cannot_enable_timer` reproduced timer activation before the fix and now passes. The guide rejects inconsistent records and requires a new preview on every unfinished run. `test_resume_each_write_and_restore_gate` verifies that a mismatch on drive two blocks activation, a retry skips the first successful drill, and timer refusal does not enable it. Proof: end-to-end subprocess against scratch mounts, real rsync and fake restic/systemctl/task (23 tests OK above). No open Critical or Important findings. Declined: hostile-disk authentication and physical disconnects; the existing mount-pin and swap tests cover local path replacement, not hardware. Cheapest recheck: `python3 -B -m unittest discover -s backup`.

## Transcripts

Captured from the entry point. Answers are listed separately where stdin is piped. Scratch fixtures isolate HOME, XDG config/state and PATH; `findmnt`, `systemd-ask-password`, restic, systemctl and task are doubles. The two resume runs share the same fixture as the preceding pause.

### Live: stop at consent

Input: `no`

```text
$ backup/first-run.sh

[1/8] Check the tools for your first backup.
restic 0.20.0 compiled with go1.27.4-X:nodwarf5 on linux/amd64
Found rsync. You can stop at any prompt and rerun this guide.
Read your private backup settings and identify the mounted drives? [y/N] Paused before reading settings.
```

### Scratch: missing tool

Input: `none`

```text
$ backup/first-run.sh

[1/8] Check the tools for your first backup.
Missing restic. Run this command, then restart the guide:
sudo pacman -S restic
```

### Scratch: missing config after installing the stub

Input: `yes`

```text
$ backup/first-run.sh

[1/8] Check the tools for your first backup.
restic fixture
Found rsync. You can stop at any prompt and rerun this guide.
Read your private backup settings and identify the mounted drives? [y/N] 
[2/8] Match your private settings to the mounted drives.
Restore your private config.toml to /tmp/tmpdz7e8uxq/home/config/routine-backup/config.toml before restarting.
```

### Scratch: uninterrupted run

Input: `yes 1 yes yes yes yes yes yes yes yes`

```text
$ backup/first-run.sh

[1/8] Check the tools for your first backup.
restic fixture
Found rsync. You can stop at any prompt and rerun this guide.
Read your private backup settings and identify the mounted drives? [y/N] 
[2/8] Match your private settings to the mounted drives.
Library (source only): 4T  'library'  '/tmp/tmpqg29wmr1/library'
  1: 4T  'one'  '/tmp/tmpqg29wmr1/one'
  2: 4T  'two'  '/tmp/tmpqg29wmr1/two'
Both backups get home and the encrypted store. Media is split between them.
Pick the first backup drive (1 or 2): 
[3/8] Protect the home snapshots with one passphrase for both drives.
No password file yet. Keep a copy of your new passphrase off this machine.
Create the private password file and save setup progress? [y/N] Private password file ready (0600).

[4/8] Prepare backup drive 1 for encrypted snapshots.
No marker or repository at '/tmp/tmpqg29wmr1/one'.
Create both here and save progress? [y/N] Repository initialized.

[5/8] Prepare backup drive 2 for encrypted snapshots.
No marker or repository at '/tmp/tmpqg29wmr1/two'.
Create both here and save progress? [y/N] Repository initialized.

[6/8] Preview the changes before writing the first backup.
Home exclusions: unlocked view, encrypted store, password file, plus:
  'cache'
The guide uses a tiny test file in home to prove both restores work.
Prepare the test file and run a logged preview? [y/N] Drive 1, cipher: 1 new or changed (0.0 MiB), 0 retained
Drive 1, home: 1 new or changed (0.0 MiB)
Drive 2, cipher: 1 new or changed (0.0 MiB), 0 retained
Drive 2, home: 1 new or changed (0.0 MiB)
Media space after reserve: drive 1: 25.9 GiB, drive 2: 25.9 GiB
Drive 1, media: 0 new or changed (0.0 MiB), 0 replacements, 0 retained
Drive 2, media: 0 new or changed (0.0 MiB), 0 replacements, 0 retained
Review the counts and available space above. Changed media files are replaced in place.
Write and verify the backup on both drives? [y/N] Drive 1, cipher: 1 new or changed (0.0 MiB), 0 retained, verified
Drive 1, home: 1 new or changed (0.0 MiB), 0 retained, verified
Drive 2, cipher: 1 new or changed (0.0 MiB), 0 retained, verified
Drive 2, home: 1 new or changed (0.0 MiB), 0 retained, verified
Media space after reserve: drive 1: 25.9 GiB, drive 2: 25.9 GiB
Drive 1, media: 0 new or changed (0.0 MiB), 0 replacements, 0 retained, verified
Drive 2, media: 0 new or changed (0.0 MiB), 0 replacements, 0 retained, verified

[7/8] Check all backup data and verify a restore.
Drive 1: run the full check and restore the test file in memory? [y/N] Drive 1: restored file matches.

[7/8] Check all backup data and verify a restore.
Drive 2: run the full check and restore the test file in memory? [y/N] Drive 2: restored file matches.

[8/8] Schedule nightly backups at 03:30 with catch-up at login.
The timer needs setup.
Install the backup job and enable the timer now? [y/N] Backup verified, both restores passed, timer enabled and active.
Next 03:30
```

### Pause after preparing drive 1

Input: `y 1 y y n`

```text
$ backup/first-run.sh

[1/8] Check the tools for your first backup.
restic fixture
Found rsync. You can stop at any prompt and rerun this guide.
Read your private backup settings and identify the mounted drives? [y/N] 
[2/8] Match your private settings to the mounted drives.
Library (source only): 4T  'library'  '/tmp/tmplnervih5/library'
  1: 4T  'one'  '/tmp/tmplnervih5/one'
  2: 4T  'two'  '/tmp/tmplnervih5/two'
Both backups get home and the encrypted store. Media is split between them.
Pick the first backup drive (1 or 2): 
[3/8] Protect the home snapshots with one passphrase for both drives.
No password file yet. Keep a copy of your new passphrase off this machine.
Create the private password file and save setup progress? [y/N] Private password file ready (0600).

[4/8] Prepare backup drive 1 for encrypted snapshots.
No marker or repository at '/tmp/tmplnervih5/one'.
Create both here and save progress? [y/N] Repository initialized.

[5/8] Prepare backup drive 2 for encrypted snapshots.
No marker or repository at '/tmp/tmplnervih5/two'.
Create both here and save progress? [y/N] Paused. Run the guide again to resume.
```

### Resume 1: prepare drive 2 through first restore

Input: `y y y y y n`

```text
$ backup/first-run.sh

[1/8] Check the tools for your first backup.
restic fixture
Found rsync. You can stop at any prompt and rerun this guide.
Read your private backup settings and identify the mounted drives? [y/N] 
[2/8] Match your private settings to the mounted drives.
Library (source only): 4T  'library'  '/tmp/tmplnervih5/library'
  1: 4T  'one'  '/tmp/tmplnervih5/one'
  2: 4T  'two'  '/tmp/tmplnervih5/two'
Both backups get home and the encrypted store. Media is split between them.
Resuming your saved setup.

[3/8] Protect the home snapshots with one passphrase for both drives.
Private password file ready (0600).

[5/8] Prepare backup drive 2 for encrypted snapshots.
No marker or repository at '/tmp/tmplnervih5/two'.
Create both here and save progress? [y/N] Repository initialized.

[6/8] Preview the changes before writing the first backup.
Home exclusions: unlocked view, encrypted store, password file, plus:
  'cache'
The guide uses a tiny test file in home to prove both restores work.
Prepare the test file and run a logged preview? [y/N] Drive 1, cipher: 1 new or changed (0.0 MiB), 0 retained
Drive 1, home: 1 new or changed (0.0 MiB)
Drive 2, cipher: 1 new or changed (0.0 MiB), 0 retained
Drive 2, home: 1 new or changed (0.0 MiB)
Media space after reserve: drive 1: 25.9 GiB, drive 2: 25.9 GiB
Drive 1, media: 0 new or changed (0.0 MiB), 0 replacements, 0 retained
Drive 2, media: 0 new or changed (0.0 MiB), 0 replacements, 0 retained
Review the counts and available space above. Changed media files are replaced in place.
Write and verify the backup on both drives? [y/N] Drive 1, cipher: 1 new or changed (0.0 MiB), 0 retained, verified
Drive 1, home: 1 new or changed (0.0 MiB), 0 retained, verified
Drive 2, cipher: 1 new or changed (0.0 MiB), 0 retained, verified
Drive 2, home: 1 new or changed (0.0 MiB), 0 retained, verified
Media space after reserve: drive 1: 25.9 GiB, drive 2: 25.9 GiB
Drive 1, media: 0 new or changed (0.0 MiB), 0 replacements, 0 retained, verified
Drive 2, media: 0 new or changed (0.0 MiB), 0 replacements, 0 retained, verified

[7/8] Check all backup data and verify a restore.
Drive 1: run the full check and restore the test file in memory? [y/N] Drive 1: restored file matches.

[7/8] Check all backup data and verify a restore.
Drive 2: run the full check and restore the test file in memory? [y/N] Paused. Run the guide again to resume.
```

### Resume 2: second restore and timer

Input: `y y y`

```text
$ backup/first-run.sh

[1/8] Check the tools for your first backup.
restic fixture
Found rsync. You can stop at any prompt and rerun this guide.
Read your private backup settings and identify the mounted drives? [y/N] 
[2/8] Match your private settings to the mounted drives.
Library (source only): 4T  'library'  '/tmp/tmplnervih5/library'
  1: 4T  'one'  '/tmp/tmplnervih5/one'
  2: 4T  'two'  '/tmp/tmplnervih5/two'
Both backups get home and the encrypted store. Media is split between them.
Resuming your saved setup.
First backup already verified.
Drive 1: full check and restore already passed.

[3/8] Protect the home snapshots with one passphrase for both drives.
Private password file ready (0600).

[7/8] Check all backup data and verify a restore.
Drive 2: run the full check and restore the test file in memory? [y/N] Drive 2: restored file matches.

[8/8] Schedule nightly backups at 03:30 with catch-up at login.
The timer needs setup.
Install the backup job and enable the timer now? [y/N] Backup verified, both restores passed, timer enabled and active.
Next 03:30
```
