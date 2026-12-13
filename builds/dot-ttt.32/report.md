# dot-ttt.32 — build handoff

**Do not enable yet.** One home item was unreadable on both scans. Restic is not installed. No real backup writes, markers, password files, package installs, user-unit installs or timer enables were performed. No vault unlock or mount. The owner still needs to review the private config, fix access, run and verify the first backup, and restore from each drive. Keep the ticket open.

`backup/routine.py` runs independent cipher and encrypted home jobs per destination, then plans split media across both drives. A destination needs an exact mounted UUID and regular `.routine-backup` marker. Media needs both drives. Existing copies are refreshed in place, new files assigned to the drive with more space after reserves, and space shortages fail before media writes. Changed media is replaced and counted, not versioned. Dated displaced cipher files and all restic snapshots are retained. Destination-only files are counted, not deleted. Failures produce one Omarchy notification; success is quiet. Last 30 logs: `${XDG_STATE_HOME:-$HOME/.local/state}/routine-backup/`.

## Real-drive estimates

UUID-checked markerless **rsync dry runs only**, as authorized. No saved item lists. Counts are planned files/links for cipher, files for media and regular files for home. The home estimate used approved exclusions and metadata only, not restic. The live tree changed between passes. Both home totals are incomplete lower bounds, not stored sizes.

| Drive | Job | Count | Bytes | Notes |
|---|---|---:|---:|---|
| 1 | cipher | 17,756 | 1,752,719,905 | 0 extras |
| 2 | cipher | 0 | 0 | 0 extras |
| 1 | media | 1 | 9,299 | 1 changed, 0 extras |
| 2 | media | 548 | 7,515,062,034 | 24 changed, 111,232 extras retained |
| 1 | home | 1,331,071 | 140,024,610,159 | exit 23, 1 permission denial |
| 2 | home | 1,331,071 | 140,024,670,846 | exit 23, 1 permission denial |

Free bytes 213,606,506,496 and 311,064,023,040. Preview reserve 176,277,442,850 each. Unset `reserve_bytes` means 32 GiB plus estimated home and cipher until the repository config exists, then 32 GiB. Initialization already counts as existence; set a conservative explicit reserve before first backup if needed, then set growth headroom explicitly per drive after seeding (32 GiB suggested). Actual placement can change with free space.

## Owner sequence

Use the repository root containing these commits. `backup/README.md` has the copyable guarded shell blocks, including the restore drill. Run the following yourself in order:

1. `sudo pacman -S restic`, then `restic version`. Read `${XDG_CONFIG_HOME:-$HOME/.config}/routine-backup/config.toml` (created privately, real directory 0700, file 0600). Compare all mounts and UUIDs to `lsblk -f`, and review the exclusions and both vault paths. `password_file` is still a placeholder. Fix the unreadable item locally using the README access check in the affected folder identified to the coordinator. Do not add exclusions or run the backup as root.
2. Choose a strong passphrase, retain an offline copy, and set `pw` to a new private absolute filename under your key folder. Run `(umask 077; set -C; systemd-ask-password 'New repository passphrase' > "$pw")`. Confirm nonempty mode 600 and set the config field to that absolute path, not the secret.
3. For each verified destination set `drive` and `uuid` from the config. Use README step 3's guarded subshell: `cd` to the drive, check `findmnt -nro UUID -M .` equals the expected UUID, create the marker once with noclobber `: > .routine-backup`, then `restic -r ./home-restic --password-file "$pw" init`. Expect two distinct repository IDs. Stop on existing markers/repositories or mismatches.
4. `python3 -I backup/routine.py` for the normal no-write preview. Require exit 0, no unreadable items and adequate space. Review totals. Only then run `python3 -I backup/routine.py --apply`. Expect six job results plus a media plan, no failed verification, no notification and exit 0. Share the summary with the coordinator before closing the ticket.
5. For each drive run `restic -r "$drive/home-restic" --password-file "$pw" check --read-data`. Expect no errors. Nightly `check` reads metadata plus one rotating 1/30 pack subset per date; missed days can leave gaps. The full check reads every pack. Neither proves source coverage. Rsync checksum dry comparisons cover the full cipher source and planned media transfers only, not untouched media. A same-size, same-timestamp media change can be missed.
6. Restore a small unchanged file from each drive separately to a fresh `mktemp -d` directory with `restic restore latest --target "$scratch" --include "$sample"` using the repository and password environment in README. `sample` is an absolute source path. `cmp -- "$sample" "$scratch$sample"` must exit 0 each time. Never restore over the original. Scratch drill here: restored one synthetic cipher file from each scratch destination and compared bytes successfully.
7. Only after successful runs and restores: `task dot:backup-enable`, then `systemctl --user list-timers routine-backup.timer`. Expect 03:30 local nightly with Persistent catch-up at next user-manager start. Rerun the task after script or timer updates.

## Review against 5f20ebaa59dc2d959ee25144c15e50e65e576a1d

### Standards

No outstanding tracked machine data or hook failures. Private settings outside git. CI includes the scratch suite on Omarchy. Pre-existing untracked `.pi/` left alone.

### Spec

Important acceptance gap: real home backup and restic verification are untested. `backup/routine.py` uses a test double in scratch tests only. Neither the real timer nor notification delivery has been exercised. Systemd verification passed and `is-enabled` returned `not-found`. No real restore attempted. Home is incomplete until owner fixes access and reruns.

### Risk

Tests reproduced rsync replacing conflicting path types without a delete option, and abbreviated `--apply` accepting writes. Both now fail closed. Scratch tests also covered wrong UUID, absent drive/marker, path swap after validation, symlink targets, media space and split, corrupt transfers, exclusions, unreadable errors, retained extras, versions and rotation. No protection claimed against malicious disks or concurrent modification of backup trees. Under the approved split some media have only one backup copy.

## Commits and gate

- `a59378f39bedc6c24dfa1d371ec0664d432804fa` jobs, config example, tests
- `cf0aada38ccc32e40f6bb99e01cad98712aede26` timer, opt-in task, instructions
- `b9d1b8626d26f621320dc96ab97ba3222ff1b594` explicit apply and cipher type protection

`python3 -B -m unittest discover -s backup`: 16 OK. `docket check`: valid. `systemd-analyze --user verify backup/routine-backup.{service,timer}`: exit 0. `git diff --check` against base: clean. Both hooks passed on all commits, including gitleaks. `task ci:run` tail: `Ran 16 tests ... OK` / `✅ All CI checks passed`. Branch only; no push or PR.
