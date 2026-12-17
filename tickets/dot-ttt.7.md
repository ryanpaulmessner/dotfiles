---
id: dot-ttt.7
title: "In what order are the drives emptied and reformatted?"
type: decision
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.6"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "Order approved: home copies, saves sign-off, small SSD, 1TB NVMe, 1TB SATA, 2TB SATA, hard disk, Windows drive last"
---

## Question

Only 1.7T is free natively and the hard disk holds 2.4T, so drives must be freed in sequence. Which drive goes first, where does each drive's kept data wait while it is reformatted, and at which points does the user sign off?

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Answer (user, board card, 2026-11-22): order approved. 1) copy into the home directory on the Omarchy drive: Windows profile files, all game saves, WoW (Retail + Forever, all logs), the old home directory, Postgres dumps, and the recently played games; 2) user confirms the saves list; 3) small SSD to scratch; 4) 1TB NVMe to games drive 1; 5) 1TB SATA SSD to backup B; 6) 2TB SATA SSD to backup A; 7) hard disk: media to backups, verify, reformat, copy back, verify; 8) Windows drive last, after the Windows-encrypted files are decrypted: games drive 2, remove the Windows boot entry. Every step that erases anything gets its own approval card with a verification summary. Sizes checked: media 2.39T on 3.6T; backup 2.50T on 2.73T; home items about 1.05T including games against 1.72T free.
