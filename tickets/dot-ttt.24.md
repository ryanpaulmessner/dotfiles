---
id: dot-ttt.24
title: "Step 5: reformat the 1TB SATA SSD as backup B"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.23"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "1TB SATA SSD erased and adopted as /data/backup-b; verified"
---

## Question

Same procedure, mounted at /data/backup-b. Before approval: the WoW copy is verified and adopted on Linux (Retail and Forever both launch), Warcraft III and the older Documents folder are verified in the home copy.

## Notes
- 2026-11-22 user: Done 2026-11-22: user approved on a card and ran the adoption script. Verified by the coordinator: the 1TB SATA SSD is one btrfs filesystem labelled backup-b, mounted at /data/backup-b from fstab by UUID, owned by the user, write test passed, 930G free; its NTFS line is gone from fstab; the three remaining Windows volumes are still read-only.
