---
id: dot-ttt.28
title: "Media library: one naming scheme and an approved old-name to new-name map"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-23
closed: 2026-11-23
close_reason: "Approved rename map applied to the media drive (24,740 files) and both backups (5,011 and 19,729); each re-hashed against a translated manifest carrying the original checksums, 0 problems on all three. Journals kept for undo. Not covered, by design: season/episode and album-folder names."
---

## Question

Rationalize directory names across the media library (video, music, documents, comics). Propose one consistent naming scheme and an old-name to new-name map covering every top-level and second-level media folder; the user approves the scheme and then the map before anything is renamed.

Constraints:
- Nothing is renamed or moved on the NTFS hard disk, and the backup manifests are never edited.
- The map is a file kept outside this public repo (it contains personal folder names), next to the manifests.
- Verification must survive the rename: the copy-back is verified against the original manifests first; the rename is then applied on the Linux filesystem, a translated manifest is derived from the original manifest plus the map, and the renamed tree is re-hashed against it. File count and every checksum must match; no two old paths may map to one new path.
- The same map is applied to the backup copies so backup and library stay path-identical.

Proposed sequencing (coordinator recommendation): copy back verbatim, verify, then rename in place. Renames on one filesystem are instant and reversible from the map, and the reformat window is not lengthened.

Done when: scheme approved, map approved, rename applied on the media drive and both backups, translated manifest verifies with zero mismatches.

## Notes
- 2026-11-23 claude: Answer (user, board card, 2026-11-22): media-player style. Readable names with capitals and spaces in the layout media servers expect (Movies/Title (Year), TV/Show/Season NN, Music/Artist/Album, plus Books, Comics, Courses). Next: draft the rename list for approval.
- 2026-11-23 claude: 2026-11-22: rename list drafted from the manifests only (no drive touched): 24,740 files mapped, zero path collisions, 13 names unsettled (missing year or unclear title). Proposed top level: Movies, TV, DVD Rips, Sports, Music, Podcasts, Courses, Books, Comics. The list, its builder script and the per-file map live outside the repo beside the manifests. A handful of personal documents found among the media are routed to the home directory and the encrypted area instead of the media drive. Awaiting approval of the list.
- 2026-11-23 claude: Answer (user, board card, 2026-11-22): not yet, rework. Requirement: where a flat layout would put hundreds of sibling folders in one place, group them into appropriate subfolders.
- 2026-11-23 claude: Answer (user, board card, 2026-11-22): group films by decade. List redrafted: Movies/<decade>/<Title (Year)>, the 2010s split into 2010-2014 and 2015-2019, undated films in an Unknown year folder; loose music books sorted into Guitar, Piano, Theory, Songbooks and Tabs. 24,740 files mapped, zero collisions, 7 names unsettled. Awaiting approval.
- 2026-11-23 claude: Answer (user, board card, 2026-11-22): rename list approved as redrafted (films by decade, 2010s in two halves). The approved per-file map is frozen beside the manifests with its checksum. Remaining: apply on the media drive after the copy-back verifies, apply the same map to both backups, verify against the translated manifest.
- 2026-11-23 claude: Renames applied on /mnt/media 2026-11-23: 24,740 files renamed, translated manifest re-hashed with 0 problems (rename/mnt-media.renamed.xxh128, journal mnt-media.journal.tsv). Same map now running on both backup drives. Career papers from '_Personal to file' copied to ~/Documents/Career and verified; the one tax paper still needs copying into the vault.
