---
id: dot-ttt.8
title: "Can Steam on Linux reuse game files copied from the NTFS libraries, or must games be re-downloaded?"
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
close_reason: "Copy+verify is plausible but unproven; pilot 3 games, else re-download; saves come from the Windows profile, not the library"
---

## Question

After copying a Windows Steam library folder to a Linux filesystem, does Steam on Linux (Proton) accept the existing files after a verify, per game or per library? What breaks when a library stays on NTFS? What is the recommended way to move about 85 installed games, and what is lost by re-downloading (saves, shader caches, mods)?

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 user: Answer (research, 2026-11-22; report builds/dot-ttt.8/report.md; nothing tested on the machine): copy-then-verify probably works per game for Windows-only titles if the appmanifest is copied and 'Steam Play for all other titles' is enabled first, but this is inference: Valve documents no Windows-to-Linux copy and its tracker has open reports of full re-downloads. Games with a native Linux depot mostly re-download unless Proton is forced per game. Running from NTFS is unsupported, and the current windows_names mounts block Proton prefixes. Re-downloading loses only in-folder mods and time; saves live in the Windows profile either way and non-Cloud saves must be copied from there before Windows is retired. Recommended: back up profile saves, pilot three games, bulk-copy only if the pilot validates.
- 2026-11-22 user: Confirmed in practice 2026-11-22: copied Windows game folders plus app manifests were accepted by Steam on Linux with only small patches; one game launched and played. The library had to be under /mnt (not /data) and registered by editing libraryfolders.vdf with Steam closed.
