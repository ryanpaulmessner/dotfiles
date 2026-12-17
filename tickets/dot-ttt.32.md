---
id: dot-ttt.32
title: "Routine backup: media drive, vault mirror and home folder, scheduled and verified"
type: task
status: closed
priority: 1
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-14
close_reason: "Owner completed the guided first run on the Omarchy machine on 2026-12-14: apply run verified every job on both drives with no unreadable items (vault cipher mirror, encrypted home snapshots with restic check, media), the test file restored and matched from each drive (receipts restored-0 and restored-1), and the nightly 03:30 timer is enabled and active with its next run scheduled. Guide and fixes merged in pull requests 60 and 62. Not exercised: the failure notification, and the timer's first unattended run. Drive 2 holds about 111,000 media files no longer on the source; reported only, nothing deleted."
---

## Why
No routine backup exists (checked 2026-12-13: no timer or service). The two backup drives and the vault's encrypted mirror were last refreshed by hand on 2026-11-24, and the media server adds files daily, so they drift. Named as open in dot-ttt.19 and dot-ttt.30. Owner approved filing this in dot-q-0257f00a42f093fe.

## Earlier decisions that still hold
- Both backup SSDs hold a full backup of the media library, plus the vault mirror and home folder backups (2026-11-23).
- Only the encrypted form of the vault is ever copied; the vault is never opened by the backup.
- Backups are additive unless the owner approves a deletion.

## Acceptance
- [ ] A scheduled job (systemd user timer) copies the media drive to both backup drives, mirrors the vault's encrypted store, and backs up the home folder, with an exclude list the owner has seen
- [ ] Each run verifies what it copied and writes a short log; a missing drive or a failed run raises a desktop notification, and success is quiet
- [ ] Nothing is deleted from a backup without an explicit, separate approval; the job says what it would delete
- [ ] A restore of one file from each backup has been tried and written down
- [ ] The owner has seen one real run's summary

## Ask first
The schedule, the home folder exclude list, and anything that deletes. The builder reads folder names and sizes only: it does not open personal files or the vault.

## Notes
- 2026-12-13 user: 2026-12-13: built and merged-ready (pull request pending). Owner decisions: nightly 03:30 with catch-up (dot-q-74db4d874dd2f8c5); media split across both drives, home and vault on both (dot-q-591f1e3458bad41e); home encrypted with restic, proposed excludes (dot-q-c6804725f132d894). Open: owner installs restic, fixes one unreadable item, creates passphrase and markers, first real run, restore drill from each drive, then enables the timer. Not verified by the build: real home backup, restic check, timer, notification.
- 2026-12-13 user: 2026-12-13: owner marked the first-run step cannot do; asked why (dot-q-e2616121561288e3) he wrote: 'the steps are hard to follow'. Coordinator is building a guided first-run script and a shorter README.
