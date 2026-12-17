# dot-ttt.9: ntfs3 read-write mounts and a safe one-way copy off NTFS

Researched 2026-11-22 against kernel v7.2 sources (running kernel 7.2.15). "Source" marks what a primary
source states; "Inference" marks my reading of code or logs. Nothing was remounted or written.

## Local observations

- Six NTFS volumes are in `/etc/fstab` as `ntfs3` with
  `uid,gid,umask=022,windows_names,noatime,nofail,x-systemd.device-timeout=5` (read-write by default).
- This boot's kernel log has 70 visible `Correct links count -> N` lines (N from 1 to 11), all on one device,
  plus `callbacks suppressed` lines totalling about 16,000 more that the rate limiter dropped.
- Three inodes were logged twice on the same device.
- The log has no `volume is dirty` or `failed to replay log file` line, and `ntfs3: Read-only LZX/Xpress
  compression included` is present. `ntfs-3g` is not installed.

## 1. What "Correct links count" means, and whether it reaches the disk

Source, [`fs/ntfs3/inode.c` v7.2, `ntfs_read_mft()`][inode]: while loading an MFT record the driver counts
its `$FILE_NAME` attributes (`names`, DOS 8.3 names included). If that differs from the record header's
`hard_links` field it logs the message, sets the in-memory `rec->hard_links = names`, and sets
`ni->mi.dirty = true`. The code comment reads "Correct minor error on the fly. Do not mark inode as dirty."

Source, [commit 110b24eb1a74][c110] (2024, maintainer): Windows treats such a mismatch as a minor error;
chkdsk reports nothing and `/f` silently corrects it. The same message says the pre-fix driver, which
ignored DOS names, "changes the content of the file system". That older bug is fixed in 7.2.

Is it written? Inference from the v7.2 code:

- The in-memory record is flagged dirty but the VFS inode is not, so writeback is not scheduled for it.
- The record is written only if `ni_write_inode()` later runs for that inode ([`frecord.c`][frecord]:
  `if (ni->mi.dirty) mi_write(...)`). That happens when something else dirties the inode: a modification, or
  an access-time update when `noatime` is not set.
- `ntfs_evict_inode()` does not write, so an untouched inode drops the correction when it leaves the cache.
- `ni_write_inode()` returns immediately on a read-only superblock, so under `ro` it can never be written.

Local evidence agrees: three inodes logged twice means the first correction was not on disk at the second
load. So on this setup (`noatime`, reads only) the corrections were almost certainly not written. That is
not a guarantee for the whole volume: any inode that was also modified would carry its correction to disk.

Open question: why this volume has so many mismatches. The source says chkdsk regards them as harmless; I
did not identify the files. A kernel bugzilla entry titled "NTFS3 'Correct links count' excessive logging"
(id 219123) exists but could not be fetched.

## 2. What ntfs3 writes on a read-write mount when files are only read

All from v7.2 source; the list is what the code permits, not a trace of this machine.

- **Journal at mount.** `log_replay()` replays `$LogFile` if it holds pending work. On a read-write mount it
  then writes fresh restart pages to `$LogFile`, and may fill the log with 0xFF
  ([`fslog.c`][fslog], [`fsntfs.c` `ntfs_loadlog_and_replay()`][fsntfs]). Under `ro` each of these is skipped.
- **Access times.** Without `noatime`, reads update atime; `ni_write_inode()` then rewrites the file's MFT
  record and the duplicate info in the parent directory index. Any pending link-count correction goes with
  it. The current fstab has `noatime`, which closes this path.
- **Volume dirty flag.** Set on the first modifying operation and cleared at unmount
  (`ntfs_set_state()`), not on read.
- **Boot sector.** If the primary boot sector is bad and the backup good, a read-write mount rewrites the
  primary ([`super.c`][super]).
- **Refusals.** A read-write mount fails if the dirty flag is set and `force` is absent, or if the journal
  cannot be replayed. All six volumes mounted, so neither applied here.

Inference: with `noatime` and a clean journal, read-only use of a read-write ntfs3 mount writes at most the
`$LogFile` restart pages at mount time. Under `ro` I found no write path at all.

## 3. Risks of ntfs3 read-write, fast startup, and ntfs-3g

- **No hibernation check in ntfs3.** Inference: the string "hiber" does not occur anywhere in v7.2
  `fs/ntfs3`, and [ntfs3.rst][doc] has no hibernation or `norecover` option. ntfs3 decides only on the
  dirty flag and the journal.
- **ntfs-3g does check.** Source, [ntfs-3g(8)][man]: "If either Windows is hibernated or its fast restart is
  enabled, partitions on internal disks are forced to be mounted in read-only mode", because otherwise "the
  NTFS file systems on internal disks may be left in an inconsistent state and changes made by Linux may be
  ignored by Windows." [ArchWiki NTFS-3G][aw3g] adds that with fast startup the metadata of all mounted
  partitions is restored to its earlier state, "As a consequence, changes made on Linux may be lost."
- **Consequence.** Inference: a Windows 11 volume left by "Shut down" with fast startup on can be mounted
  read-write by ntfs3 with no warning. Writes then risk loss or corruption when Windows resumes. Reading is
  not affected by that mechanism, but the on-disk state may lag what Windows held in its cache.
- **ntfs3 maturity.** Source, [ntfs3.rst][doc]: full journaling is on the todo list; only replay exists.
  `force` is "Not recommended for use." [ArchWiki NTFS][aw]: "There is no objectively best driver at the
  moment." Source history shows the driver has written wrong metadata before (the link-count bug above) and
  still receives out-of-bounds and corruption fixes each cycle. Forum reports of ntfs3 corrupting volumes
  exist; I found no confirmed upstream root cause for them and give them low weight.
- **ntfs-3g read-write.** Source, [ntfs-3g(8)][man]: `recover` is the default and "The Windows logfile is
  cleared, which may cause inconsistencies." So ntfs-3g also discards the journal rather than honouring it.

Neither driver is a reason to mount a migration source read-write. The only risk that matters for a
one-way copy is the driver modifying the source, and `ro` removes it for both.

## 4. Mount options for a one-way verified copy, and read-side pitfalls

Options:

- **`ro` with ntfs3: recommended.** No write path found in v7.2 under `sb_rdonly`. An unclean journal is
  left unreplayed, and a later `remount,rw` is refused in that case ([`super.c`][super]).
- **`ro,norecover` with ntfs3: do not use.** `norecover` is an ntfs-3g option; ntfs3's parameter table has
  no such entry. Inference: the mount is rejected, and with `nofail` the volume is silently absent.
- **ntfs-3g `ro`: worse for this job.** Without its system-compression plugin, WOF-compressed files appear
  as broken symlinks to "unsupported reparse point" ([ArchWiki NTFS-3G][aw3g]). A Windows 11 system volume
  has many such files. It is also FUSE and slower. Its one advantage is alternate data streams as xattrs.
- `windows_names` only restricts creation and is inert under `ro`. Do not add `nohidden`: it hides files
  with the HIDDEN attribute ([ntfs3.rst][doc]). `showmeta` is not needed.

Pitfalls, with how each fails:

| Case | ntfs3 v7.2 behaviour | Failure mode |
| --- | --- | --- |
| Junctions, symlinks | Shown as symlinks; junction targets rewritten assuming the same volume ([inode.c][inode]) | Safe if the copy keeps links as links. Following them (`rsync -L`, `cp -L`) duplicates data or loops |
| WOF "compact" (Xpress/LZX) | Decompressed on read; this kernel has the support built in | None |
| NTFS native compression, sparse | Read supported ([ntfs3.rst][doc]) | None |
| Deduplicated (server feature) | `open()` returns `EOPNOTSUPP`, logs "read deduplicated not supported" ([file.c][file]) | Loud: the copy tool reports an error |
| OneDrive online-only placeholders | Cloud tags are not name surrogates, so the file is presented as a regular file ([frecord.c][frecord]) | **Silent.** Inference: the data is not on disk, so the copy holds no real content and a checksum compare still passes |
| Alternate data streams | Ignored in 7.2; ADS support was added upstream after it ([commit be310476e886][cads]) | **Silent** omission. Usually only `Zone.Identifier` |
| Trailing dot or space, reserved names | "Existing such files can still be read and renamed" ([ntfs3.rst][doc]) | None on a Linux destination |
| Case | Case-sensitive lookup unless `nocase`; names are preserved | None on a case-sensitive destination |
| Hard links | Reported with a shared inode number | Copied as separate files unless the tool preserves them (`rsync -H`) |
| Security descriptors, DOS attributes | Only via `system.ntfs_security` and `system.ntfs_attrib` xattrs | Not copied by default; ownership is the mount's `uid`/`gid` |

A source-versus-destination checksum only proves the copy matches what the driver returned. It cannot see
the two silent cases. Check them separately: list OneDrive folders in Windows or look for the OFFLINE and
RECALL bits in `system.ntfs_attrib`, and treat any copy-tool error (especially `EOPNOTSUPP`) as incomplete.

## Direct answer

1. The message means the MFT record's hard-link count did not equal the number of name attributes. ntfs3
   fixes it in memory. In 7.2 it reaches disk only if that inode is written for another reason, and never
   under `ro`. Here the evidence says it was not written. Windows treats the mismatch as harmless.
2. Read-only use of a read-write ntfs3 mount can still write `$LogFile` at mount, and atime plus parent
   directory updates when `noatime` is absent.
3. ntfs3 has no hibernation or fast-startup check, so a read-write mount of a fast-startup volume is
   accepted silently; ntfs-3g forces read-only there. Neither driver should hold the source read-write.
4. Mount with ntfs3 and plain `ro`. Not `norecover` (invalid for ntfs3), not ntfs-3g (breaks WOF files
   without a plugin). If Windows still boots, do a full shutdown first (`shutdown /s /t 0`, or
   `powercfg /h off`) so the on-disk state is current.

Recommended `/etc/fstab` options for each of the six volumes until the copy is verified:

```
UUID=<volume-uuid> /mnt/win/<name> ntfs3 ro,uid=1000,gid=1000,umask=022,noatime,nofail,x-systemd.device-timeout=5 0 0
```

Copy with links preserved and not followed, hard links preserved if wanted, and all errors captured, for
example `rsync -aH` followed by a checksum pass.

[inode]: https://github.com/torvalds/linux/blob/v7.2/fs/ntfs3/inode.c
[frecord]: https://github.com/torvalds/linux/blob/v7.2/fs/ntfs3/frecord.c
[fslog]: https://github.com/torvalds/linux/blob/v7.2/fs/ntfs3/fslog.c
[fsntfs]: https://github.com/torvalds/linux/blob/v7.2/fs/ntfs3/fsntfs.c
[super]: https://github.com/torvalds/linux/blob/v7.2/fs/ntfs3/super.c
[file]: https://github.com/torvalds/linux/blob/v7.2/fs/ntfs3/file.c
[doc]: https://github.com/torvalds/linux/blob/v7.2/Documentation/filesystems/ntfs3.rst
[c110]: https://github.com/torvalds/linux/commit/110b24eb1a749bea3440f3ca2ff890a26179050a
[cads]: https://github.com/torvalds/linux/commit/be310476e8868ebe7a2ce8fb0e7b229535723963
[man]: https://github.com/tuxera/ntfs-3g/blob/edge/src/ntfs-3g.8.in
[aw]: https://wiki.archlinux.org/title/NTFS
[aw3g]: https://wiki.archlinux.org/title/NTFS-3G
