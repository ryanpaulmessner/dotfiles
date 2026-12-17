---
id: dot-ttt.10
title: "What filesystem and encryption setup suits secondary data drives on Omarchy?"
type: decision
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "Per-drive LUKS2+btrfs, key-file unlock, fstab by UUID at /data/<role>; no pooling"
---

## Question

For secondary internal drives on Omarchy (root is LUKS + btrfs with snapper): btrfs or ext4 for a games SSD, a media hard disk and a backup drive; whether and how to encrypt them and unlock at boot without extra prompts; mount conventions (fstab vs systemd units, mount location); and what Omarchy itself documents or ships for extra drives.

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Answer (research, 2026-11-22; report builds/dot-ttt.10/report.md): one filesystem per drive, no pooling; LUKS2 + btrfs (compress=zstd, CoW on) for every role incl. the hard disk, ext4 the conservative alternative for games; unlock via per-volume key file in /etc/cryptsetup-keys.d on the encrypted root plus a passphrase keyslot and header backup (TPM2 weak while Secure Boot is off); fstab by UUID at /data/<role> with nofail, home folders symlinked in. Omarchy ships nothing for extra internal drives; its Battle.net installer hard-codes ~/Games/battlenet. Gaps: ArchWiki not fetched; /etc/crypttab unread; passphrase-cache unlock untested. Encrypt-games, mount root name and backup location remain user choices (layout decision).
- 2026-11-22 claude: Correction 2026-11-22: mounting under /data is wrong for game libraries on this machine. The Steam client's runtime container does not expose /data (observed in its mount namespace); it exposes /home and /mnt among others. Mount location is being re-decided on a card.
- 2026-11-22 claude: Decision changed 2026-11-22: adopted drives are mounted under /mnt/<role>, not /data/<role>, because Steam's runtime container does not expose /data. Current mounts: /mnt/games1, /mnt/backup-a, /mnt/backup-b, /mnt/scratch; planned: /mnt/media, /mnt/games2.
