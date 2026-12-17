---
id: dot-ttt.25
title: "Step 6: reformat the 2TB SATA SSD as backup A"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.24"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "2TB SATA SSD erased and adopted as /data/backup-a; verified"
---

## Question

Same procedure, mounted at /data/backup-a. Before approval: its recently played games and install-folder saves are verified in the home copy.

## Notes
- 2026-11-22 user: Done 2026-11-22: user approved on a card and ran the adoption script. Verified by the coordinator: the 2TB SATA SSD is one btrfs filesystem labelled backup-a, mounted at /data/backup-a from fstab by UUID, owned by the user, write test passed, 1.9T free; its NTFS line is gone from fstab; the hard disk and the Windows drive are still read-only.
