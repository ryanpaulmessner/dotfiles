---
id: dot-ttt.13
title: "Remount the Windows volumes read-only for the migration"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.9"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "All six Windows volumes are mounted read-only, in fstab and live; verified"
---

## Question

With the user's approval, change the six NTFS mounts to read-only using the options the driver research recommends, so nothing on a source changes while it is inventoried, checksummed and copied. Needs root.

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: User approved on the board (2026-11-22): prepare the fstab lines and remount command; user applies with sudo; coordinator verifies from the mount table.
- 2026-11-22 user: Done 2026-11-22: user ran the remount script with sudo. Verified by the coordinator: all six NTFS mounts show ro in the mount table, /etc/fstab has six 'ntfs3 ro,' lines, a write attempt returns 'Read-only file system'. Backup of the previous fstab is /etc/fstab.bak-pre-ro. windows_names was dropped from fstab.
