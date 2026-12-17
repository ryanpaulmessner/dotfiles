---
id: dot-ttt.15
title: "Build the checksum manifest of everything being kept"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.1","dot-ttt.13","dot-ttt.4"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "All kept data has checksum manifests; 169 Windows-encrypted files unreadable; comics folder is an exact duplicate"
---

## Question

Read-only on the sources. Using the agreed tool and format, checksum every file in the kept classes, write the manifests outside the repo, and report byte-identical duplicates. The hard disk alone is several hours of reading.

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 claude: Done 2026-11-22. Manifests (xxh128, one per source set) are in ~/Documents/omarchy-migration/manifests with a summary file each. Hard disk: 141,436 files hashed in 3h25m, no I/O errors in the kernel log; 169 files could not be read, all Windows-encrypted (list kept outside the repo). Windows profile, AppData save locations, Steam userdata, WoW, the kept games and small settings folders each have their own manifest. Duplicate finding: the comics '616' folder exists twice on the hard disk, 5,464 files, byte-identical in both places (108G). The hard-disk manifest is split into backup sets A (TV and Movies, 1,658G) and B (the rest, 642G without the duplicate) and the old home directory (17.6G).
