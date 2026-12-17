---
id: dot-ttt.6
title: "What is the target layout: which drive holds what, with which filesystem, encryption and mount point?"
type: decision
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.1","dot-ttt.10","dot-ttt.12","dot-ttt.2","dot-ttt.3","dot-ttt.5"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "Media on hard disk, backup on the two SATA SSDs, games on the two NVMe drives; no drive encryption, an encrypted area for personal-identifier documents"
---

## Question

For each of the six drives being adopted: its role (games, media, backup, scratch, retired), filesystem, whether it is encrypted and how it unlocks at boot, its mount point, and how its folders appear under the home directory. Are any drives pooled, and is the oldest small SSD kept at all?

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Answer (user, board cards, 2026-11-22). Layout: all media on the hard disk (one library); the second copy of irreplaceable files on the 2TB and 1TB SATA SSDs, split by folder; games on the 2TB and 1TB NVMe drives; the 240G SSD is scratch; WoW logs, Windows profile files and the old home directory live in the home directory on the Omarchy drive. One btrfs filesystem per drive, mounted by UUID at /data/<role>, home folders linked in. Encryption: none on the adopted drives. User note: secrets go to 1Password; documents with personal identifiers (tax documents, ID scans and the like) go in a separate encrypted area instead of encrypting everything. The home directory on the Omarchy drive is already encrypted, so it is that area for the primary copy; the backup of that area on a plain drive still needs an encrypted container (not yet specified).
