---
id: dot-ttt.23
title: "Step 4: reformat the 1TB NVMe as games drive 1"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.22"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "1TB NVMe erased and adopted as /data/games1; verified"
---

## Question

Same procedure as step 3, mounted at /data/games1. Before approval: its recently played games and install-folder saves are verified in the home copy. Afterwards add it as a Steam library.

## Notes
- 2026-11-22 claude: User approved on a card (2026-11-22) with the note 'copy over return of reckoning first'. Done: the whole Return of Reckoning client copied to ~/Games/from-windows and verified (2,519 files, 13.2G, zero mismatches). No process has files open on the drive.
- 2026-11-22 claude: Done 2026-11-22: user ran the adoption script. Verified by the coordinator: the 1TB NVMe is one btrfs filesystem labelled games1, mounted at /data/games1 from fstab by UUID, owned by the user, write test passed, 930G free; its NTFS line is gone from fstab; the four remaining Windows volumes are still read-only.
