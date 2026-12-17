# dot-ttt.10: filesystem and encryption for secondary data drives on Omarchy

Researched 2026-11-22, read-only, on the target machine (systemd 262, cryptsetup 2.8, btrfs-progs 7.1).
"Source" lines are what a primary source states. "Inference" lines are my reasoning and are not tested here.

Gaps: the ArchWiki refused automated fetches, so the dm-crypt and Steam articles were not read. The local man
pages (the upstream text) stand in for them. I found no Valve document that recommends a filesystem for Steam
libraries on desktop Linux. `/etc/crypttab` is root-only and was not read.

## 1. Filesystem per role

Sources:

- Valve's Proton wiki covers only NTFS: "Valve discourages the usage of NTFS to store a steam library as it may
  lead to unexpected errors", mainly because Proton creates file names (with `:`) that NTFS rejects.
  <https://github.com/ValveSoftware/Proton/wiki/Using-a-NTFS-disk-with-Linux-and-Windows>
- The Proton requirements page states no filesystem requirement.
  <https://github.com/ValveSoftware/Proton/wiki/Requirements>
- btrfs(5): compression is off by default and set per mount (`compress=zstd[:level]`). "Nodatacow implies
  nodatasum, and disables compression." `ssd` mode is autodetected from the device's rotational flag, and
  `discard=async` is the default where the device supports it.
  <https://btrfs.readthedocs.io/en/latest/btrfs-man5.html>
- btrfs status page: compression and the `single` profile are rated OK, defrag "mostly OK" ("extents get
  unshared"), RAID56 "unstable". Case folding is not listed, and `mkfs.btrfs -O list-all` here offers no
  casefold feature. <https://btrfs.readthedocs.io/en/latest/Status.html>
- ext4(5): `casefold` gives per-directory case-insensitive lookup (`chattr +F`), since kernel 5.2.
- btrfs hardware notes: hard disks "typically fail at the level of individual sectors or small clusters";
  SSDs tend to fail whole. <https://btrfs.readthedocs.io/en/latest/Hardware.html>
- mkfs.btrfs(8): on one device, metadata defaults to DUP (two copies) and data to single.
- Secondary source only: the Steam Deck formats SD cards as ext4 with casefold
  (<https://github.com/Trevo525/btrfdeck>). That is a SteamOS choice, not guidance for desktop libraries.

Inference, per role:

| Role | Pick | Why |
| --- | --- | --- |
| Games (Steam/Proton, Battle.net) | btrfs, `compress=zstd`, CoW left on | Same tooling as root; checksums; compression saves some space. Do not use `nodatacow`: it turns off checksums and compression for little gain on an SSD. ext4 is the conservative alternative and the only one with casefold, which Proton does not require. |
| Media on the hard disk | btrfs, `compress=zstd:1` or none | Files are written once and read in sequence, so CoW fragmentation is not a concern. Checksums plus a periodic `btrfs scrub` report silent corruption, which ext4 and xfs cannot do. Video and music are already compressed; btrfs skips files that do not shrink. |
| Backup copy | btrfs | Checksums, read-only snapshots, and `btrfs send/receive` from the root filesystem's snapshots. |

xfs has no advantage here: no data checksums, cannot shrink, and no casefold benefit for these roles.
On a single disk btrfs detects data corruption but cannot repair it (one data copy); only metadata is duplicated.

## 2. Encryption and unlocking without extra prompts

Sources (crypttab(5), systemd-cryptenroll(1), local man pages; online at
<https://www.freedesktop.org/software/systemd/man/latest/crypttab.html> and
<https://www.freedesktop.org/software/systemd/man/latest/systemd-cryptenroll.html>):

- Third crypttab field is a key file path. If it is `none` or `-`, "a key file named after the volume to unlock
  ... suffixed with .key is automatically loaded from the /etc/cryptsetup-keys.d/ and /run/cryptsetup-keys.d/
  directories, if present. Otherwise, the password has to be manually entered during system boot."
- `nofail`: "the system will not wait for the device to show up and be unlocked, and boot will not fail if this
  is unsuccessful ... the mount point itself also needs to have the nofail option, or the boot will fail."
- `discard`: "improves performance on SSD storage but has security implications."
- `password-cache=` (default yes): an interactively entered password is cached in the kernel keyring for 2.5
  minutes and tried on other volumes.
- `tpm2-device=auto` unlocks with a TPM2 key enrolled by `systemd-cryptenroll`. `--tpm2-pcrs=` binds the key to
  boot measurements; the default binds to no PCRs. PCR 7 tracks Secure Boot state. `--tpm2-with-pin` adds a PIN.
- The Omarchy manual: "Full-disk encryption is mandatory" for the root drive.
  <https://learn.omacom.io/2/the-omarchy-manual/93/security>

Observed on this machine: a TPM2 chip is present, Secure Boot is disabled, and the root volume is opened in the
initramfs from kernel command-line parameters, with `discard` allowed.

Inference, options compared:

| Option | Prompts | Protects against | Cost |
| --- | --- | --- | --- |
| No encryption | none | nothing; a pulled or discarded drive is readable | simplest; a game library holds little that is private |
| LUKS2 + key file in `/etc/cryptsetup-keys.d/` on the encrypted root | none | theft and disposal, exactly as well as root | key file must be root-only (`0400`); if root is lost, the drive opens only with a second keyslot, so also add a passphrase slot and keep a header backup |
| LUKS2 + same passphrase as root, relying on the cache | none if the cache reaches late boot | same | fragile: depends on the initramfs hook passing the passphrase on; not verified here |
| LUKS2 + TPM2 enrolment | none | a drive removed from the machine | with Secure Boot off and no PCR binding, anything booted on this machine can unseal the key; firmware changes can force the passphrase fallback |

The key file is the best fit: it adds no secret that is weaker than the root passphrase, and it does not depend
on Secure Boot. Secondary volumes are opened after root is mounted, so they need no initramfs change.

## 3. One pooled filesystem or one per drive

Sources:

- mkfs.btrfs(8): on multiple devices the data default is `single` (since 5.8; raid0 "was not suitable as
  default") and the metadata default is raid1.
- btrfs(5), `degraded`: with data `single` across two devices, "in case some of the data chunks are stored on
  sdb, then the constraint of single/data is not satisfied and the filesystem cannot be mounted."
- Devices of different sizes can be combined and added or removed while mounted.
  <https://btrfs.readthedocs.io/en/latest/Volume-management.html>

Inference: do not pool. With no redundancy, a pool turns one drive failure into the loss of the whole
filesystem instead of one drive's contents. btrfs has no tiering, so a pool of NVMe, SATA and a hard disk places
files on any member and a game can land on the slowest one. Separate filesystems keep failure and speed
per-drive, let a drive be pulled or repurposed alone, and cost only the need to choose where things go. Steam
handles several library folders itself. The one reasonable pool is two SSDs of similar speed as a single games
volume, if one large library matters more than losing both on a failure; games are re-downloadable.

## 4. Mounting

Sources:

- systemd.mount(5): "configuring mount points through /etc/fstab is the preferred approach to manage mounts for
  humans. For tooling, writing mount units should be preferred."
- `nofail`: the mount is "only wanted, not required" and "boot will continue without waiting".
  `x-systemd.device-timeout=` caps the wait for a missing device (fstab only). `x-systemd.automount` mounts on
  first access.
- FHS 3.0: `/mnt` is a "mount point for a temporarily mounted filesystem"; `/media` is for removable media.
  <https://refspecs.linuxfoundation.org/FHS_3.0/fhs/ch03s12.html>,
  <https://refspecs.linuxfoundation.org/FHS_3.0/fhs/ch03s11.html>

Observed: the existing fstab already mounts the NTFS volumes with `nofail,x-systemd.device-timeout=5`. Device
names here are not stable (the fstab comment for `/boot` names a different NVMe node than the one mounted now),
so entries must use `UUID=`. Omarchy's `udiskie` mounts removable media under `/run/media/<user>`.

Inference:

- Use `/etc/fstab` with `UUID=`, `nofail`, `x-systemd.device-timeout=`, `noatime`, and the same btrfs options as
  root. Add `nofail` to the matching crypttab lines. `x-systemd.automount` is optional; it speeds boot slightly
  and hides a missing drive until first access.
- Mount under a dedicated top-level directory such as `/data/<role>` (`/data/games`, `/data/media`,
  `/data/backup`). `/mnt` is for temporary mounts and `/media` and `/run/media` belong to removable-media tools.
  Mounting whole drives under home ties them to one user and puts them inside home backups and snapshots.
- Name mounts by role, not by drive model, so a drive swap does not change paths.
- Create one btrfs subvolume per top-level folder and give the user ownership of it.
- Point home folders at the drives with symlinks (`~/Videos -> /data/media/Videos`), or set the paths in
  `~/.config/user-dirs.dirs`. With `nofail`, a missing drive leaves a dangling symlink, not an empty folder that
  programs silently fill on the root drive.
- Steam: add a library folder on the drive in Steam's storage settings; leave `~/.local/share/Steam` in place.

## 5. What Omarchy ships or documents

Local install (`/usr/share/omarchy`) and manual (<https://learn.omacom.io/2/the-omarchy-manual>):

- No support for extra internal drives: nothing writes `/etc/fstab` or `/etc/crypttab` entries for them, and the
  manual has no page on secondary drives. The `omarchy` skill does not mention them.
- `omarchy-drive-password` changes the LUKS passphrase of any LUKS drive (it lists every `crypto_LUKS` device),
  with `omarchy-drive-select` and `omarchy-drive-info` as helpers. It does not create or enrol volumes.
- `format-drive <device> <name>` wipes a disk and makes one exFAT partition, for portable drives
  (<https://learn.omacom.io/2/the-omarchy-manual/58/shell-functions>). Not suitable for these roles.
- `udiskie --automount` starts with the session, and `gvfs` is installed, for removable media only.
- FIDO2 setup (`omarchy-setup-security-fido2`) covers sudo and polkit, not disk unlock. There is no TPM tool.
- `omarchy-snapshot` and the snapper config cover the root filesystem only.
- Gaming: Steam, Lutris, Heroic and Battle.net installers
  (<https://learn.omacom.io/2/the-omarchy-manual/71/gaming>). The Battle.net installer hard-codes its Wine
  prefix to `~/Games/battlenet`, and RetroArch uses `~/Games`. To keep those on a games drive, make `~/Games` a
  symlink to it (or mount a subvolume there) before installing.

So this is plain Arch work: `cryptsetup`, `mkfs.btrfs`, crypttab and fstab by hand or from this repo's tasks.

## Recommended default

1. One filesystem per drive: GPT, one partition, LUKS2, btrfs with a label, no pooling.
2. Unlock with a per-volume key file in `/etc/cryptsetup-keys.d/<name>.key` (root-only), a crypttab line with
   `nofail` (plus `discard` on SSDs, matching root), and a passphrase in a second keyslot as the fallback.
   Store a `cryptsetup luksHeaderBackup` of each drive off the machine.
3. fstab by `UUID=` at `/data/<role>` with `noatime,compress=zstd,nofail,x-systemd.device-timeout=10`.
4. Roles: games on the fastest free SSDs (second 2 TB first, then a 1 TB); media on the 4 TB hard disk, since
   2 TB of media does not fit a 2 TB drive with room to grow; home folders symlinked into `/data/media`.
5. A monthly `btrfs scrub` on each data filesystem.
6. Leave the 240 GB SSD out, or use it as scratch space.

## Choices that remain the user's

- Whether game drives are encrypted at all. Unencrypted is defensible for re-downloadable games; encrypting
  everything keeps one rule and covers saved logins inside Wine prefixes.
- Key file (recommended) or TPM2. TPM2 becomes reasonable only if Secure Boot is turned on.
- btrfs or ext4 for the games drives, and whether to pool two SSDs into one games volume.
- Where the backup lives. A second disk in the same machine guards against a drive failure, not against theft,
  fire, or deleting the wrong thing unless snapshots are kept; an external or off-site copy is still needed.
  Candidates: the 2 TB SATA SSD, or a subvolume on the hard disk next to the media.
- Whether the media goes on the hard disk (space, slower, audible) or is trimmed to fit an SSD.
- Mount root name (`/data` or other) and whether to use `x-systemd.automount`.
- Whether the hard disk's age and SMART health justify trusting it with the only copy of anything.
