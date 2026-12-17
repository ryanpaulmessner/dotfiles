---
id: dot-ttt.9
title: "Is the ntfs3 driver safe to leave read-write on these volumes, and what read-only options should the migration use?"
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
close_reason: "ntfs3 plain ro; link-count fixes not persisted; OneDrive placeholders and alternate streams need a separate check"
---

## Question

The six NTFS volumes are mounted read-write with ntfs3, and the kernel logged link-count corrections on the Windows system volume during a read-only scan. What does ntfs3 write on a read-write mount when only reading, what are the known data-loss risks, and which mount options (ro, norecover, ntfs-3g instead) are recommended for a one-way copy off NTFS?

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Answer (research, 2026-11-22; report builds/dot-ttt.9/report.md; code reading of kernel v7.2, not observation): the 'Correct links count' message is an in-memory fix of a mismatch Windows treats as harmless; it reaches disk only if that inode is written for another reason and never under ro. Three inodes were logged twice this boot, so the corrections were almost certainly not written. A read-write ntfs3 mount that is only read can still write journal restart pages at mount. ntfs3 has no hibernation/fast-startup check. Use ntfs3 with plain ro (keep uid, gid, umask, noatime, nofail); norecover is invalid for ntfs3 and with nofail would silently drop the volume; ntfs-3g read-only breaks Windows-compressed files. Two gaps a checksum compare cannot see: OneDrive online-only placeholders (copied as files with no real content) and alternate data streams (ignored). Copy with links preserved not followed, hard links preserved, all errors captured. Not verified: bugzilla/lore unreachable; cause of the many mismatches unknown.
