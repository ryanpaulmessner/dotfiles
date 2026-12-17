---
id: dot-ttt.22
title: "Step 3: reformat the 240G SSD as scratch space"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.20"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "Small SSD erased and adopted as /data/scratch; verified"
---

## Question

After the user confirms the saves list and approves this step on a card: confirm nothing kept remains only on this drive, then new partition table, one btrfs filesystem, fstab entry by UUID at /data/scratch with nofail, no encryption. The user runs the root commands. Verify the mount and a write test.

## Notes
- 2026-11-22 user: Done 2026-11-22: user approved on a card, then ran the adoption script. Verified by the coordinator: the 240G SSD is one btrfs filesystem labelled scratch, mounted at /data/scratch from fstab by UUID (noatime, compress=zstd, nofail), owned by the user, write test passed, 222G free; its NTFS line is gone from fstab; the other five Windows volumes are still mounted read-only. Previous fstab saved beside it. The adoption script is now proven on a real drive. The empty old mount directory under /mnt/win remains (needs root to remove).
