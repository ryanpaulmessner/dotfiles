# dot-ttt.11: adopting an existing WoW install in Battle.net under Proton

Researched 2026-11-22. "Stated" means a source says it. "Inferred" means my reasoning from the sources and
from the local prefix. Nothing here was tested: Battle.net and the game were not launched.

## Local facts (read-only inspection)

- The prefix `~/Games/battlenet` is a Proton prefix (`config_info` names GE-Proton11-12, `pfx -> .`) started by
  `umu-run` with `PROTONPATH=GE-Proton GAMEID=umu-battlenet`. No Lutris, Bottles or Heroic config exists.
- The prefix and `/home` are on btrfs (zstd), about 1.7 TB free. The Windows install is on an `ntfs3` mount.
- The prefix game folder holds one flavor (`_forever_`, product `wowf`), its own `Data/`, a 697-byte
  `.build.info` (one product) and a `.product.db` that embeds the path
  `C:/Program Files (x86)/World of Warcraft`.
- The Windows folder holds `_anniversary_`, `_classic_`, `_classic_beta_`, `_classic_era_`, `_forever_`,
  `_retail_`, `_xptr_`, `Data/`, a 1.6 KB `.build.info`, `.product.db`, `Launcher.db`, `.patch.result`.
  The seventh flavor is `_forever_`, the one already installed on Linux.
- `dosdevices` has a custom `w: -> /mnt`, added after prefix creation. It survived later launches, so
  Proton did not remove it here.
- `_forever_/WTF` in the prefix already holds copied account data (`WTF.old` and a `WTF.linux-backup.*` sit
  beside it). A native CurseForge config directory exists and `_forever_/.curseclient` is present.

## What the sources state

### CASC layout and the root files

- One `Data` folder in the root holds storage for all products; `Cache`, `Logs`, `WTF`, `Interface/AddOns`
  are per-product subfolders. `.build.info` in the root is "cached build information for each product sharing
  the storage"; each flavor folder has a `.flavor.info` naming its product. The Battle.net agent writes
  both, not the game. <https://wowdev.wiki/TACT>
- `Data/data/` holds `data.NNN` archives and sixteen `.idx` journals that map keys to archive number and
  offset. A `shmem` file sits beside them, is recreated on each client start, and stores the data path:
  "When the file is written by the Battle.Net client, it is an absolute path." <https://wowdev.wiki/CASC>

### Adopting an existing folder (question 1)

- Blizzard's "Battle.net App Can't Locate Game" article says a reinstall is not needed when the app shows
  Install for an installed game. <https://us.support.blizzard.com/en/article/18681> A second article covers
  "This folder doesn't contain the correct version of this game" and tells you to use Scan for Games or
  locate manually. <https://us.support.blizzard.com/en/article/123231>
  Both articles redirect to a login, so I read search snippets only, not the full steps.
- Blizzard's only documented way to move a game is uninstall and reinstall at the new location.
  <https://us.support.blizzard.com/en/article/151376> (snippet only). Copying a folder between machines is
  not an officially documented procedure.
- A Blizzard staff forum reply for the "correct version" error: delete `Wow.exe` in the flavor folder, then
  click Install; it "will recreate the file and use all of the existing game data that is already there."
  <https://us.forums.blizzard.com/en/wow/t/folder-doesnt-contain-correct-version-of-game/417528>
- User reports, not staff: clicking Install and choosing the existing folder flipped the button to Play
  "within seconds" when Locate and Scan had failed; that user had more free space than the install size.
  <https://eu.forums.blizzard.com/en/wow/t/626436> A user who copied files between computers could not use
  Install for lack of free space; the suggested fix was deleting the single 1 KB file in `Data/data` and
  repairing. <https://eu.forums.blizzard.com/en/wow/t/cant-locate-game-after-transferring-it-from-one-computer-to-another/355086>
- The Warcraft Wiki lists "Copy a working Windows install" as an install method: copy `World of Warcraft`
  (and `Battle.net`) into the prefix's `drive_c/Program Files (x86)`, and "give read/write access to the WTF
  folder (otherwise WoW will crash)"; it also suggests deleting `Config.wtf` so the game regenerates it.
  <https://warcraft.wiki.gg/wiki/World_of_Warcraft_functionality_on_Wine>

### Library on another mount (question 2)

- umu runs the game in the Steam Runtime container, which exposes the whole home directory and only a
  subset of other host paths. More paths are added with `STEAM_COMPAT_LIBRARY_PATHS` (colon-separated
  absolute paths) or `PRESSURE_VESSEL_FILESYSTEMS_RW`/`_RO`.
  <https://github.com/Open-Wine-Components/umu-launcher/wiki/Frequently-asked-questions-(FAQ)>
- "Valve discourages the usage of NTFS to store a steam libray as it may lead to unexpected errors"; names
  invalid on Windows (a colon) cause disk errors on NTFS, and Windows Fast Startup can leave the partition
  read-only. <https://github.com/ValveSoftware/Proton/wiki/Using-a-NTFS-disk-with-Linux-and-Windows>
- Wine bug 51538, "Multiple games fail to launch from NTFS partitions after Linux 5.13", is closed
  NOTOURBUG (kernel side); copying to ext4 fixed it. A Battle.net-on-NTFS report (bug 52029, missing DLL
  after a few days) is closed as its duplicate; commenters note `windows_names` does not affect case
  handling. <https://bugs.winehq.org/show_bug.cgi?id=51538> <https://bugs.winehq.org/show_bug.cgi?id=52029>
- Blizzard staff acknowledged, on Windows, that symlinks in the addon folder being deleted on update was a
  known Battle.net issue. <https://us.forums.blizzard.com/en/wow/t/why-is-wow-deleting-symlink-folders-now/311108/18>
  (search snippet only).

### AddOns, WTF, logs, addon managers (question 3)

- Native Linux builds exist for both tools: the Warcraft Logs uploader release v9.3.65 ships
  `warcraftlogs-v9.3.65.AppImage`, and WowUp 2.25.5 ships `WowUp-2.25.5.AppImage` (checked through the
  GitHub releases API). <https://github.com/RPGLogs/Uploaders-warcraftlogs/releases>
  <https://github.com/WowUp/WowUp/releases>
- The uploader's live-log mode watches a folder you choose; the log is `WoWCombatLog*.txt` in the flavor's
  `Logs` folder. <https://www.archon.gg/wow/articles/help/uploader>
- I found no primary source on AddOns/WTF case sensitivity, addon symlinks or file watchers under Wine. The
  Warcraft Wiki Wine pages do not mention them. Everything on those topics below is inference.

## Inference

1. **Copying works, merging does not.** The `.idx` journals index `data.NNN` by number and offset, so the
   Windows `Data` cannot be overlaid on the prefix's `Data`; archive numbers collide. Replace the prefix's
   game folder as a whole. The Windows `Data` already contains the `_forever_` content, so nothing is lost.
2. **`.build.info` must travel with `Data`.** It is the list of builds in that storage. Without it the agent
   has no record of what the folder contains.
3. **Battle.net adopts one product at a time.** Each of the seven flavors needs its own Install or Locate
   pointed at the same folder. Expect a short verify plus a download for any flavor patched since Windows
   last ran it.
4. **Free space is checked before adoption** (both forum reports turn on it). 1.7 TB free covers it here.
5. **Case.** Wine does case-insensitive lookups on a case-sensitive filesystem, so the game finds
   `Interface/AddOns` whatever its case. Native tools (CurseForge, WowUp, the uploader) are case-sensitive.
   The risk is a merge: copying `Interface/Addons` onto an existing `Interface/AddOns` leaves two folders,
   and the game and the addon manager may each pick a different one. A whole-folder copy from NTFS cannot
   create duplicates, because NTFS never held two names differing only in case.
6. **Combat logs** are plain text files the game only appends to. Copying history is safe, and they compress
   well on btrfs zstd. A native uploader reads them by Linux path with no Wine involved.
7. **NTFS in place** (pointing Battle.net at `W:\win\...`) would avoid the copy, but it lands on the
   discouraged setup above and lets two agents (Windows and Linux) write one CASC store. Not recommended.
8. **Drive letter beats symlink** for a separate native mount: Battle.net then sees a real drive and
   measures free space on it, and there is no symlink for an updater to replace. Either way the target must
   be exposed to the container, or the path appears empty inside it.

## Per-install state: do not copy (question 4)

| Path | Why |
| --- | --- |
| `ProgramData/Battle.net`, `ProgramData/Blizzard Entertainment`, `Program Files (x86)/Battle.net` | Agent database of install paths, launcher binaries and login state; the prefix has its own. The wiki's method copies `Battle.net`; skip that, the launcher is already installed. |
| `users/*/AppData/*/Battle.net`, `Blizzard Entertainment` | Launcher settings and saved login. |
| `Data/data/shmem` | Recreated on start; holds an absolute path when Battle.net wrote it (wowdev). |
| `<flavor>/Cache`, `<flavor>/D3D12`, `vkd3d-proton.cache*` | GPU and driver-specific caches. |
| `<flavor>/WTF/Config.wtf` | Graphics API, monitor and resolution settings from the Windows machine (the wiki suggests regenerating it). |
| `<flavor>/Errors`, `<flavor>/Logs/*.log` | Crash dumps and client logs; not the combat logs. |
| `.product.db` (root) | Embeds the install path. Inferred: harmless if the path matches, rewritten on Locate; safe to leave the copied one and let the agent rewrite it. |

Safe to copy: `Data/` (minus `shmem`), `.build.info`, `Launcher.db`, `.patch.result`, every flavor folder
with its `.flavor.info`, `Interface/AddOns`, `WTF/Account` (SavedVariables, macros, bindings), `Fonts`,
`Screenshots`, and `Logs/WoWCombatLog*.txt`.

## Direct answer

1. Yes. Copy the whole Windows folder into the prefix and use Install (choose the existing folder) or
   "Locate the game" per flavor; Battle.net verifies instead of downloading. This rests on staff forum
   replies, user reports and the Warcraft Wiki, not on a Blizzard article I could read in full. Known
   failures: "doesn't contain the correct version" (fix: delete the flavor's `Wow.exe`, Install again),
   the free-space check, a stale `shmem` or small index file, and merging two `Data` folders.
2. Yes on a native Linux filesystem, as a drive letter in `dosdevices`, provided the mount is exposed to
   the umu container. No on NTFS in place.
3. No sourced Wine-specific breakage for AddOns, WTF or combat logs. The real risks are case-duplicate
   folders after a merge and symlinks inside the game folder. Use the native AppImage uploader and a native
   addon manager pointed at the prefix path.
4. See the table above.

## Recommended procedure

1. Quit Battle.net and make sure no `Agent.exe` or `wineserver` runs for the prefix. Boot Windows once
   beforehand and shut down fully (Fast Startup off) so the NTFS volume is clean.
2. Move the prefix's current game folder aside as a backup; keep its `_forever_/WTF` and
   `_forever_/Interface` to compare later:
   `mv "World of Warcraft" "World of Warcraft.linux-orig"` inside `drive_c/Program Files (x86)`.
3. Copy the Windows folder whole, never as a merge:
   `rsync -a --no-perms --info=progress2 --exclude='Cache/' --exclude='D3D12/' --exclude='Errors/'
   --exclude='shmem' --exclude='vkd3d-proton.cache*' "<windows>/World of Warcraft/"
   "<prefix>/drive_c/Program Files (x86)/World of Warcraft/"`.
   To defer the 65 GB of combat logs, add `--exclude='WoWCombatLog*.txt'` and copy them afterwards.
4. In each flavor, rename `WTF/Config.wtf` to `Config.wtf.windows` so the game writes a fresh one.
5. Check for case duplicates: `find . -maxdepth 3 -iname addons` should print one line per flavor.
6. Start Battle.net. For each game version, choose Install with location `C:\Program Files (x86)` (the
   parent, so the client resolves `World of Warcraft`), or use "Locate the game". Do one flavor first and
   confirm it reaches Play without a full download before doing the other six.
7. On "doesn't contain the correct version": delete that flavor's `Wow.exe` (or its Classic equivalent) and
   Install again. If it still fails, run Scan and Repair before considering a re-download.
8. Point the native addon manager and the Warcraft Logs AppImage at
   `<prefix>/drive_c/Program Files (x86)/World of Warcraft/<flavor>`.
9. Keep the Windows folder untouched until every flavor has launched and logged a fight on Linux.

If the library must live on another native drive: copy to that drive instead, add
`ln -s /path/to/library "<prefix>/dosdevices/g:"`, add the path to `STEAM_COMPAT_LIBRARY_PATHS` in the
launcher script, and Install to `G:\`.

## Open items to verify by doing

- Whether `/mnt` and other non-home mounts are visible inside the umu container without extra variables.
- Whether this Battle.net build adopts all seven products from one folder without a repair pass.
- How CurseForge for Linux and WowUp treat a Wine prefix path and folder case (no source found).
