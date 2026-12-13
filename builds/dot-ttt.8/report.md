# dot-ttt.8: moving a Windows Steam library to Linux (Proton)

Researched 2026-11-22. Read-only: nothing was copied, mounted or changed, and the behaviour below was not
tested on this machine. "Source" marks what a cited page states; "Inference" marks my reasoning from it.

## 1. Does Steam on Linux accept copied Windows game files?

No Valve document describes the Windows-to-Linux copy. What the sources do say:

- Source: Steam Support's "Moving a Steam Installation and Games" describes moving `steamapps` to a new
  location and then verifying the installed games, and warns that without a backup a failed move means
  reinstalling each game. It is written for Windows-to-Windows moves.
  <https://help.steampowered.com/en/faqs/view/4BD4-4528-6B2E-8327> (page body is script-rendered; read through
  a search summary, not directly)
- Source: SteamPipe stores each depot as a manifest (file list) plus roughly 1 MB chunks, and a client updating
  a game downloads only the chunks it lacks. <https://partner.steamgames.com/doc/sdk/uploading>
- Source: a depot with an OS set "is only mounted on systems of given OS"; multi-platform games are meant to
  split platform-specific files into per-OS depots and may share a common depot.
  <https://partner.steamgames.com/doc/store/application/depots>
- Source: Proton runs the Windows build; prefixes live in the same library as the game, under
  `steamapps/compatdata/<appid>/pfx/`. <https://github.com/ValveSoftware/Proton/wiki/Proton-FAQ>

Inference: a Windows-only game uses the same Windows depots under Proton as on Windows, so a copied
`steamapps/common/<game>` plus its `appmanifest_<appid>.acf` should validate with little or no download.
Acceptance is per game (one appmanifest per app); the library is only the folder Steam scans for them.
Copying `common/` without the appmanifest leaves Steam unaware of the game (community reports only:
<https://steamcommunity.com/discussions/forum/1/595137242880589986>).

Known failure modes, from open issues in Valve's tracker (user reports; Valve staff triaged but gave no
root cause in any of them):

- Steam deletes or fully re-downloads installed Windows games when "Enable Steam Play for all other titles"
  is off or gets switched off. <https://github.com/ValveSoftware/steam-for-linux/issues/5901>
- Changing a game's Proton version or compatibility tool has triggered whole-game re-downloads.
  <https://github.com/ValveSoftware/steam-for-linux/issues/5761>
- A library attached to a fresh Linux install queued Proton games for full reinstall, and validation did not
  help; closed as a duplicate of #5901. <https://github.com/ValveSoftware/steam-for-linux/issues/11177>
- Restoring a Windows-made Steam backup on Linux re-downloaded the game on the first attempt.
  <https://github.com/ValveSoftware/steam-for-linux/issues/6136>

Inference: reuse is likely but not guaranteed, and the main avoidable risk is Steam meeting the copied
manifests before Steam Play is enabled for all titles. A small pilot settles it before 2.7 TB is copied.

## 2. Games with a native Linux build

- Source: OS-specific depots mount only on that OS (Steamworks depots page above).
- Source (community, not Valve): users report that Steam on Linux installs the Linux build when one exists,
  and that forcing a Proton tool in Properties > Compatibility makes Steam fetch the Windows build instead;
  one thread reports the choice not always sticking.
  <https://steamcommunity.com/app/2657850/discussions/0/4357872384982100742/>

Inference: for a game with a Linux depot, Steam on Linux will by default replace the Windows-only depots
with the Linux ones. Files in a depot shared by all platforms are reused; the rest is downloaded. So copied
Windows files save little for native titles unless Proton is forced for that game, which keeps the Windows
depots. I found no Valve statement on how much is reused when switching, and #5761 shows switches that
re-downloaded everything. Forcing Proton is a per-game setting, so decide per game: native build
(re-download) or Windows build under Proton (copied files stay useful).

## 3. What breaks when the library stays on NTFS

- Source: "Application files installed by Steam for Linux should not be shared (e.g. between Windows and
  Linux). This is a requirement of the Steam for Linux client."
  <https://github.com/ValveSoftware/steam-for-linux/blob/master/RelNotes.md#installation>
- Source: the Proton wiki page on NTFS is user-contributed and marked not official: "Valve discourages the
  usage of NTFS to store a steam libray as it may lead to unexpected errors", "You WILL run into problems
  where games don't start", and it calls the setup "an unsupported environment" for bug reports. It notes a
  report of data loss, that Windows Fast Startup can leave the volume read-only, and that Proton creates
  names containing `:` which are invalid on Windows; its workaround is to symlink `compatdata` to a Linux
  filesystem. <https://github.com/ValveSoftware/Proton/wiki/Using-a-NTFS-disk-with-Linux-and-Windows>
- Source: ArchWiki explains the colon: Wine creates `dosdevices/c:` in each prefix, and the `windows_names`
  mount option refuses such names, so "games residing there could not start". Its fixes are mounting ntfs3
  without `windows_names`, or moving `compatdata` and the Proton tools off NTFS. It prefers the kernel driver
  over ntfs-3g for speed. <https://wiki.archlinux.org/title/Steam/Troubleshooting#Steam_Library_in_NTFS_partition>
- Source: ArchWiki reports the shader cache directory on ntfs3 often becomes corrupt ("Looks like your dir
  is corrupt"), repairable only with `chkdsk` from Windows.
  <https://wiki.archlinux.org/title/Steam#Sharing_games_with_Windows_when_using_Proton>
- Source: "prefix not owned by you" errors come from NTFS libraries not owned by the user.
  <https://github.com/ValveSoftware/Proton/wiki/Proton-FAQ>
- Source: even on a shared btrfs library, Windows leaves lock files and staging folders that cause "Disk
  write failure" and "content file locked" on Linux; ArchWiki concludes "keep separate libraries per OS".

Observed here (read-only `findmnt`): the source volumes are mounted ntfs3 with `windows_names`, which is the
exact case ArchWiki says stops Proton prefixes from being created. Inference: games would not launch from
these mounts as they stand, and repair needs Windows, which goes away with the migration. NTFS is fine as a
read-only copy source, not as a place to run from.

## 4. What is lost by re-downloading instead of copying

- Saves. Source: under Proton, saves live inside the prefix, e.g.
  `<library>/steamapps/compatdata/<appid>/pfx/drive_c/users/.../My Documents/My Games/...` (Proton FAQ).
  Source: Steam Support notes third-party saves sit in the Windows Documents "My Games" folder, outside the
  Steam folder. Source: Steam Cloud defaults to cross-platform sync and Valve "strongly recommend[s]" it,
  but a developer can lock files to one OS. <https://partner.steamgames.com/doc/features/cloud>
  Inference: Windows saves are in the Windows user profile, not in the library, so copying the library and
  re-downloading lose exactly the same thing. Cloud-enabled games sync down on first launch; for the rest,
  copy the save folder from the Windows profile into the matching path in the new prefix after the first
  launch creates it. Do this before the Windows install is retired.
- compatdata. Inference: a Windows library has none; prefixes are created on Linux at first launch. Nothing
  to migrate, nothing lost.
- Shader caches. Inference: `steamapps/shadercache` on Linux is produced for the Linux graphics stack; a
  Windows library has nothing reusable. Both paths rebuild or re-fetch it. Do not copy any `shadercache`
  folder found on the NTFS side.
- Mods. Inference: mods placed inside `steamapps/common/<game>` survive a copy and are lost on re-download.
  Verification restores files that differ from the depot, so mods that replace game files may be reverted
  even after a copy; mods that add files normally survive. Workshop items live in
  `steamapps/workshop/` and are re-fetched from subscriptions if not copied. Mod-manager state and mods kept
  in the Windows user profile are outside the library and need the same manual copy as saves.
- Time and bandwidth: 2.7 TB of download. That is the only cost that copying reliably avoids.

## 5. Other transfer routes

- Steam's Local Network Game Transfers copies installs between machines on a LAN, including to a Steam Deck.
  It needs both clients running at once, so it does not apply to a single dual-boot machine.
  <https://help.steampowered.com/en/faqs/view/46BD-6BA8-B012-CE43>
- ArchWiki mentions in-place NTFS-to-btrfs conversion. Inference: not worth the risk for data that can be
  re-downloaded, and it would carry Windows-side lock files and layout along.

## Direct answer

- Copy then verify: probably yes for Windows-only games, per game, provided the appmanifest comes along and
  Steam Play is enabled for all titles first. This is inference from how depots work plus community
  practice; Valve documents no such path and its tracker has open reports of Steam re-downloading anyway.
- Left on NTFS: unsupported by Valve, and with the current `windows_names` mounts Proton cannot create its
  prefixes. Expect games not starting, permission errors and cache corruption that only Windows can repair.
- Native Linux builds: Steam prefers the Linux depots, so those games mostly re-download unless Proton is
  forced per game.
- Re-downloading loses in-folder mods and time. It loses no saves, prefixes or shader caches that copying
  would have kept, because none of those live in a Windows library.

## Recommendation

1. Before anything else, back up the Windows user profile save locations (Documents, Saved Games, AppData)
   for games without Steam Cloud. This matters more than the game files.
2. Create the Linux libraries on btrfs or ext4 and enable "Steam Play for all other titles" while Steam
   still only knows its home library.
3. Pilot with three games from one NTFS library: one Windows-only, one with a native Linux build, one
   modded. With Steam closed, copy `steamapps/common/<game>`, `appmanifest_<appid>.acf` and any
   `workshop/content/<appid>` plus `appworkshop_<appid>.acf` into the new library. Skip `compatdata`,
   `shadercache`, `downloading` and `temp`. Start Steam and watch whether each game validates or re-downloads.
4. If the pilot validates, copy the rest one library at a time with the NTFS side mounted read-only, and let
   Steam validate each batch before the next. If the pilot re-downloads, stop copying and re-download:
   it is the supported path and costs only bandwidth.
5. For native-Linux titles, choose per game and set the compatibility tool before the first update runs.
6. Keep the NTFS volumes untouched until every game has launched once and saves are confirmed, then
   reclaim them. Never add the NTFS folders as Steam libraries on Linux.
