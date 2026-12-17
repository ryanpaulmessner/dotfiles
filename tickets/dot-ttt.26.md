---
id: dot-ttt.26
title: "Step 7: convert the hard disk: back up media, reformat, copy back"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.16","dot-ttt.25"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-23
close_reason: "Hard disk backed up to two SSDs (verified), reformatted as the native media drive, library copied back and verified (24,740 files, 0 problems), renamed and re-verified, home folders linked."
---

## Question

Copy all media and irreplaceable home items to backups A and B, split by folder (TV and Movies on A; the rest on B), and verify against the manifests. The Windows-encrypted files must already be decrypted and included. After the user approves on a card: reformat the hard disk as btrfs at /mnt/media, copy the media back from the backups, verify again, and link the home folders (Videos, Music, Documents) to it. Between the reformat and the verified copy back, the SSD copy is the only one. Resolve the duplicated comics folder by checksum first.

## Notes
- 2026-11-23 user: 2026-11-22 19:17: resumed after a shutdown at 18:46 and reboot at 19:05. Live state re-checked: all four adopted drives mounted from fstab under /mnt; the hard disk and the Windows drive mounted read-only; no filesystem errors in the kernel log; backups A and B empty (the first backup run was cut off after 2.3G of the old home directory); manifests intact in the home directory. The old WSL disk image is no longer attached (it was attached by hand before, not from fstab); everything needed from it is already copied. Backup restarted: old home, then set B, then set A, each verified against its manifest.
- 2026-11-23 user: Answer (user, board card, 2026-11-22): keep the duplicated comics '616' folder only under Ultimate Marvel Comics Collection; the Documents copy is not restored. Backup set B already matches this (it omits the Documents copy), so the copy-back is simply set A plus set B.
- 2026-11-23 claude: New scope 2026-11-22: directory names are rationalized after the copy-back (naming ticket dot-ttt.28), and the parked Archive copies are sorted afterwards (dot-ttt.29). Neither changes the backup, the manifests or the reformat approval.
- 2026-11-23 claude: 2026-11-22 23:49: backup of the hard disk complete and verified against the manifests. TV and Movies on backup A: 5,011 files, 1,658 GiB, 0 mismatches, 0 copy errors. Everything else on backup B: 130,961 files, 642 GiB, 0 mismatches, 0 copy errors (includes the old home directory, which is also in the home Archive, verified). Accounting for all 141,436 readable files on the disk: 5,011 + 130,961 + 5,464 files of the duplicated comics folder the user chose not to keep twice. Not carried over: 169 Windows-encrypted files (user: let go), the Windows page file, an empty recycle bin, an empty Steam library stub and the system volume folder. File counts on both backups match the manifests. Next: user approval to reformat.
- 2026-11-23 claude: Approval (user, board card, 2026-11-22 23:51): yes, erase the hard disk and reformat it as the Linux media drive. Chore card sent with the adoption command.
- 2026-11-23 claude: 2026-11-22 23:52: user ran the adoption command. Verified: the hard disk is one btrfs filesystem labelled media, mounted at /mnt/media from fstab by UUID (noatime, zstd, nofail), 3.7T, empty, writable by the user. Copy-back started from both backups; the old home directory is not copied to the media drive (it lives in the home Archive and on backup B).
- 2026-11-23 claude: Renamed layout verified on /mnt/media. Home links made: ~/Music -> /mnt/media/Music; ~/Videos/{Movies,TV,DVD Rips,Sports,Courses} -> media drive; ~/Media -> /mnt/media. ~/Videos/Clips stays on the home drive.
