---
id: dot-ttt.19
title: "Set up the encrypted area for documents with personal identifiers"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-12-13
close_reason: "Done: the vault exists and is locked by default, its encrypted mirror is on backup B, the papers were moved in and loose copies removed (notes of 2026-11-23). Checked 2026-12-13 from mounts and folder names only. The routine mirror moves to the backup ticket. Owner's decision in dot-q-0257f00a42f093fe."
---

## Question

User decision 2026-11-22: no drive-wide encryption on the adopted drives; tax documents, ID scans and similar go in a cordoned-off encrypted area. Decide where it lives (the already-encrypted home on the Omarchy drive, or a container), which found files belong in it (the Windows Downloads folder holds tax documents), and how its backup stays encrypted on the plain backup drives.

## Notes
- 2026-11-23 claude: Answer (user, board card, 2026-11-23): locked vault folder. A per-file encrypted folder in the home directory, unlocked on demand with a passphrase held in the password manager; the encrypted form is what gets copied to the plain backup drive.
- 2026-11-23 claude: 2026-11-23: first run of the vault setup stopped before creating the vault: the encryption tool splits its password-command option on spaces, and the password item's name contains one. Nothing was created except the installed package and the password item. Script fixed to pass the command as separate arguments; chore re-sent.
- 2026-11-23 claude: 2026-11-23: user ran the corrected setup; vault created and self-tested. Verified: encrypted store in the home directory, vault folder locked by default, open/close/status command present in the untracked local shell file, passphrase held only in the password manager. First contents: 18 papers copied in and checksum-verified, then the vault was locked again. The encrypted form (never the readable files) is mirrored to backup B and compares identical. Open items: the readable originals of these papers still exist in the home Archive and, for one tax return, on the media and backup drives; removing those is a separate approval. The vault mirror needs to be part of the routine backup.
- 2026-11-23 claude: Tax paper from the media drive's '_Personal to file' copied into the vault (checksum match); encrypted mirror on backup-b refreshed and identical. The vault was already open in Ryan's own terminal since 00:19, so it was left open.
- 2026-11-23 claude: Answer (user, board card 527069bb, 2026-11-23): keep both backup SSDs as a full backup of the media library, plus the vault mirror and home folder backups.
- 2026-11-23 claude: Answer (user, board card 3aca509c, 2026-11-23): remove both copies. Each of the 7 leftover papers was re-compared by checksum against its kept copy (home documents folder or vault), then the '_Personal to file' folder was removed from the media drive and the 1TB backup. The renamed manifests still list those 7 paths; they are expected to be absent. Vault mirror refreshed and identical.
- 2026-11-24 claude: Card c09ae349 collected 2026-11-24 (it had been answered but not picked up; same answer as the note above): keep both SSDs as a full backup. Read-only check 2026-11-24, path and size of every file: all 25,597 media-library files held on the two backups are present on the media drive at the same path and size, and every media file on the media drive is on a backup except: (a) 8,671 media-server side files added after the backups were made (artwork, info files, 1,752 subtitle files), about 1.8G; (b) 11 files sorted from the home Archive onto the media drive (10 book PDFs, 1 film, 2.9G) whose second copies exist under their old names in the old-home folder on backup-b and in the home Archive, not at the new paths; (c) 2 info files rewritten by the media server since. Vault mirror matches the live vault by path and size. Nothing was changed on either backup drive. Refreshing the backups needs a card.
- 2026-11-24 claude: Approval (user, board card 1e6a9256, 2026-11-24): copy them now. Done 2026-11-24: 7,615 files (4.3G) added to backup-a and 1,069 files (0.4G) to backup-b by additive copy, nothing deleted; every copied file verified by xxh128 against the media drive, 0 problems (lists: backup-a-refresh-2026-11-24.xxh128 and backup-b-refresh-2026-11-24.xxh128 in the migration manifests folder). Recheck by path and size: no media-drive file is missing from the backups and no backup library file is missing from the media drive. The media server keeps adding subtitles and info files, so the backups drift again until the routine backup in this ticket exists.
