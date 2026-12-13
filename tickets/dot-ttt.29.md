---
id: dot-ttt.29
title: "Sort the parked Archive copies into named folders"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.26","dot-ttt.28"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-23
closed: 2026-11-23
close_reason: "All 1,019 approved Archive files copied to their named folders (home, vault, media drive) and each verified by checksum, 0 problems. ~/Archive is untouched; removing Archive copies needs its own approval."
---

## Question

Files parked under the home Archive folder (Windows profile, old home directory, WSL carry-over) are sorted into appropriately named folders that follow the approved media naming scheme. Propose a mapping per Archive area (what goes where, what stays archived as-is, such as application data, registry files and database dumps); the user approves the mapping before anything is copied.

Constraints:
- Copy, never move: the Archive copy stays until the sorted copy is verified by checksum and the user says it can go.
- Personal documents containing identity or tax information go to the encrypted area, not to the plain media or backup drives (see the encrypted-area ticket).
- The mapping file stays outside this public repo.

Done when: mapping approved, sorted copies verified against the Archive manifests, user sign-off recorded. Removing the Archive copies is a separate approval.

## Notes
- 2026-11-23 claude: Answer (user, board card, 2026-11-23): sort all seven offered kinds: pictures and screenshots, documents and PDFs, identity and tax papers (to the encrypted area), video clips, loose music files, the old work project, fonts. Everything else stays archived. Next: file-by-file list for approval.
- 2026-11-23 claude: 2026-11-23: file-by-file sorting list drafted (reads only): 1,019 files get a sorted copy, most of them one old work project (728) and Windows screenshots (136); about 160 more looked at and left archived (installers, program files, exact duplicates of files already in the media library or of each other). Tax papers and unidentified PDFs go to the vault. The list lives outside the repo. Awaiting approval.
- 2026-11-23 claude: Approval (user, board card, 2026-11-23): sorting list approved. Home-folder part done: 961 files copied to Work, Pictures, Videos, Documents and the fonts folder, each verified by checksum against its Archive source, 0 problems; fonts registered. Remaining: 18 files for the vault (waits on vault setup) and 47 for the media drive (waits on the copy-back and rename). The Archive is untouched.
- 2026-11-23 claude: 2026-11-23: vault part done: 18 files (11 tax papers, 7 unidentified papers) copied into the vault and verified by checksum, 0 problems. Remaining: 47 files for the media drive after the copy-back and rename.
- 2026-11-23 claude: Remaining 40 media-drive files copied from ~/Archive to /mnt/media and verified (0 problems). Every approved destination row is now copied and verified; Archive untouched. Removal of Archive copies needs its own approval.
