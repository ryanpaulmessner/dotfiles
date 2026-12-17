---
id: dot-ttt.27
title: "Step 8: convert the Windows drive and remove the Windows boot entry"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: ["dot-ttt.18"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-23
close_reason: "User ran the final command 2026-11-23: former Windows drive is one btrfs filesystem labelled games2 at /mnt/games2 (owned by the user, in fstab by UUID); Windows Boot Manager entry gone, boot order is Limine first; no /mnt/win or /mnt/wsl lines left in fstab. Leftover: empty root-owned mount-point folders under /mnt/win, and adding games2 as a Steam library (Steam was running)."
---

## Question

Last step. Before approval: every other step is signed off, Postgres dumps and the WSL items are verified, and the user confirms nothing else is needed from Windows. Then detach the WSL disk image, reformat as btrfs at /mnt/games2, remove the Windows boot entry and the old EFI partition, and drop the /mnt/win and /mnt/wsl mounts from fstab.

## Notes
- 2026-11-23 claude: Answer (user, board card 74cefbf2, 2026-11-23): copy the rest of the WSL home first (credentials into the vault, the rest into the Archive, caches and toolchains excluded), verify, then ask once more before erasing.
- 2026-11-23 claude: 2026-11-23: rest of the old WSL home copied and verified by checksum, 0 problems, 0 copy errors: 12,638 credential-bearing files into the vault and 312,983 files (22G) into the Archive, plus 943 symlinks kept as links. Skipped by design: caches and toolchains only. Three links in the WSL home point into the Windows profile, whose contents were archived earlier (two are empty). Vault mirror refreshed.
- 2026-11-23 claude: Answer (user, board card 8576b63b, 2026-11-23): yes, erase the Windows drive.
