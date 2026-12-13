---
id: dot-ttt.21
title: "Step 1: copy personal data, saves, WoW and recent games into the home directory"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-23
close_reason: "Old home directory copied to ~/Archive/old-home and re-hashed against its manifest: 111,232 files, 0 problems, 0 copy errors. All step 1 sets are now copied and verified."
---

## Question

Additive copies only; nothing on a source changes (sources are read-only). Sets: Windows profile files; AppData save locations; Steam userdata and other save folders (see the saves ticket); the old home directory from the hard disk; WoW per the WoW decision (whole-folder copy staged, then adopted in Battle.net: Retail first, then Forever); 11 recently played Steam games plus Diablo IV, Warcraft III and Guild Wars 2, staged for their launchers. Each set is copied from its manifest's exact file list and re-hashed against the manifest. Unreadable files (Windows-encrypted) are listed, not skipped silently. Done when every set has a verification summary: files, bytes, mismatches, errors.

## Notes
- 2026-11-22 claude: Progress 2026-11-22: profile and save sets copied to ~/Archive/windows and verified against their manifests with zero mismatches and zero copy errors: Windows profile without AppData (2,617 files, 13.9G), AppData Roaming (23,579 files), LocalLow (945), Local minus caches (12,441), Steam userdata (1,021), Ubisoft savegames (12), older Documents folder from the 1TB SATA SSD (1,275), ten install-folder save sets (158 files). 16 junction links in the profile were listed, not copied. Still running: WoW, three non-Steam games and 11 Steam games into ~/Games/from-windows; the old home directory waits on the hard-disk manifest.
- 2026-11-22 claude: Progress 2026-11-22: copied to ~/Games/from-windows and verified against manifests with zero mismatches: the whole WoW folder (146,813 files, 215G), Diablo IV (1,346 files, 161G), Guild Wars 2 (53 files, 82G), Warcraft III (464 files, 33G); Ascension settings and addons to the archive. The 11 Steam games are still being checksummed and copied one at a time. The Linux Forever settings and addons are newer than the Windows ones (used on Linux since 2026-11-21), so they win when the copy is swapped in. Battle.net was running at the time, so the swap waits for the user.
- 2026-11-22 claude: Revised 2026-11-22: the user declined the WoW folder swap; WoW and Battle.net game data is not wanted (see the WoW ticket). The staged copies of the WoW game data, Diablo IV and Warcraft III in ~/Games/from-windows are therefore surplus and await the user's approval to delete. Guild Wars 2 and the Steam games stay staged.
- 2026-11-22 user: 2026-11-22: with the user's card approval ('Delete all three'), deleted the surplus staged copies of the WoW game data, Diablo IV and Warcraft III from ~/Games/from-windows; 333G freed (1,557G free on the Omarchy drive). The placed Retail user data and the archive are intact. Sources on the Windows drives untouched.
- 2026-11-22 claude: Progress 2026-11-22: Assassin's Creed Black Flag Resynced copied from the 1TB NVMe and verified (290 files, 72.1G, zero mismatches). Return of Reckoning and Warhammer Online settings and addons archived and verified (2,242 files). Nothing else kept remains only on the 1TB NVMe.
- 2026-11-22 user: 2026-11-22: staged games moved onto /data/games1 and re-verified at the destination against their manifests before each staging copy was removed: 8 Steam games (Cyberpunk 2077, Elden Ring, Tainted Grail, Expedition 33, Esoteric Ebb, Guild Wars Reforged, Black Flag, Order of the Sinking Star) with their app manifests under SteamLibrary/steamapps, plus Guild Wars 2 and Return of Reckoning under Games. 373G used on the games drive. Three Steam games still copying from the 2TB SATA drive. Not yet done: adding the library folder in Steam and enabling Steam Play for all titles (user, in the Steam UI); nothing has been launched from the copies.
- 2026-11-22 claude: 2026-11-22: all 11 chosen Steam games are on /data/games1/SteamLibrary with their app manifests, each verified at the destination against its manifest (zero mismatches); staging under ~/Games/from-windows is empty. 587G used on the games drive. Remaining in this step: the old home directory from the hard disk (waits on the hard-disk manifest), and the user adding the library in Steam.
- 2026-11-22 claude: 2026-11-22: Steam refused /data/games1/SteamLibrary in Add Drive with 'this is not a supported location for a Steam library folder'. Folder permissions and mount options are fine and Steam's logs say nothing. Community threads suggest Steam takes one library per mount point and wants the mount root selected (it uses a SteamLibrary folder inside), with the console command library_folder_add as a fallback. Asked the user to retry that way.
- 2026-11-22 claude: Root cause found 2026-11-22 (observed, not guessed): the Steam client runs inside its runtime container, whose mount namespace has no /data at all (it does have /home and /mnt). So Steam cannot see /data/games1, which is why Add Drive refuses it either way. The same container technology runs Battle.net here. The /data/<role> mount location recommended by the filesystem research does not work for game libraries.
- 2026-11-22 claude: 2026-11-22: user moved the four adopted drives' mount points from /data/<name> to /mnt/<name> with a root script; verified in the mount table and fstab; /data no longer exists. With Steam closed, the coordinator added /mnt/games1/SteamLibrary as library 1 with its 11 apps to both copies of Steam's libraryfolders.vdf (backups beside them) and wrote the library's own libraryfolder.vdf. Untested until Steam starts.
- 2026-11-22 user: 2026-11-22: Steam accepted the hand-registered library at /mnt/games1/SteamLibrary. User launched Cyberpunk 2077 from the copy: 'works fine'. Steam's manifests show the copied files were reused: nine games needed only small patches (59KB to 4G), none a full re-download; two have small updates queued (178M and 642M). Steam installed Proton Experimental and its Linux runtime into the same library. The copy-then-adopt route works on this machine when the library is under /mnt and registered in libraryfolders.vdf with Steam closed; the Add Drive dialog refuses it.
