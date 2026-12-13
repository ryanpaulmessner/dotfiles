# Routine backup on Omarchy

Run these commands from the repository root. Nothing here mounts a drive or opens the vault.
The two drives each get a home snapshot and a copy of the encrypted store. **The media library is split,
not replicated.** Losing one drive can lose the only backup of some media files.

## First run (owner only)

1. Run `sudo pacman -S restic`, then `restic version`. Check that both backup drives and the source
   are mounted. Compare `lsblk -f` with the UUIDs and paths in
   `${XDG_CONFIG_HOME:-$HOME/.config}/routine-backup/config.toml`. For a new machine, start from
   `backup/config.example.toml` in a private directory (0700), with file mode 0600. Never commit it.
   Review the exclusions, encrypted store and unlocked view. Use actual absolute paths, not shell
   variables. Fix access errors before proceeding: in the affected directory, outside the vault, run
   `find . -xdev \( ! -readable -o \( -type d ! -executable \) \) -print`. Inspect the results locally.
   Don't run the backup as root.
2. Choose a strong passphrase and keep a separate copy **off this machine**. In your shell, set `pw`
   to a new absolute filename in a private directory under home. Use that same path for `password_file`
   in the private config. Never put the passphrase itself in the config or shell history.

   ```sh
   (umask 077; set -C; systemd-ask-password 'New repository passphrase' > "$pw")
   test -s "$pw" && stat -c %a "$pw"  # expect 600
   ```

3. For **each** destination, set shell variables `drive` and `uuid` to its verified mount and UUID.
   Create its marker and initialize a new repository. Run once per drive. If a marker or repository
   already exists, stop and inspect it. Expect a new repository ID each time.

   ```sh
   (
     set -euC
     cd -- "${drive:?}"
     test "$(findmnt -nro UUID -M .)" = "${uuid:?}"
     test -s "${pw:?}"
     test ! -e home-restic && test ! -L home-restic || exit 1
     : > .routine-backup
     restic -r ./home-restic --password-file "$pw" init
   )
   ```

4. Run `python3 -I backup/routine.py` without flags. Review the counts, space and exclusions before
   writing. The home preview uses restic, not a size estimate. Don't start a real run with an
   incomplete preview. Use `reserve_bytes` on each drive to reserve remaining home and vault growth.
   With no override the script reserves 32 GiB, plus the two configured size estimates if the repository
   config doesn't exist yet. Initialization alone removes that extra allowance. Reserve enough for the
   first snapshots if they might fail, then set the growth allowance explicitly after success.
5. Run `python3 -I backup/routine.py --apply`. Expect three results per drive and a shared media plan,
   exit 0, no notification, no unreadable items and no failed checks. A failed job does **not** stop
   unrelated jobs. See `${XDG_STATE_HOME:-$HOME/.local/state}/routine-backup/` for the last 30 logs.
6. On each verified drive run the full check and a restore drill below. Only then run
   `task dot:backup-enable`. Confirm `systemctl --user list-timers routine-backup.timer` shows the next
   run. The timer catches up when the user manager next starts. Change `OnCalendar` in the timer and
   rerun the task to change the schedule or reinstall after updates. To pause future runs:
   `systemctl --user disable --now routine-backup.timer`.

## Check and restore one file from each drive

Set `sample` to the absolute path of a small, unchanged regular file included in the home snapshot.
Use a fresh restore directory on each pass. Never restore over the source to test a backup.

```sh
(
  set -eu
  cd -- "${drive:?}"
  test "$(findmnt -nro UUID -M .)" = "${uuid:?}"
  test -f .routine-backup
  export RESTIC_REPOSITORY=./home-restic RESTIC_PASSWORD_FILE="${pw:?}"
  restic check --read-data
  scratch=$(mktemp -d)
  restic restore latest --target "$scratch" --include "${sample:?}"
  cmp -- "$sample" "$scratch$sample" && echo 'Restored file matches'
)
```

Expect no check errors and a matching file. Remove the scratch copy when finished. For media, look
under `media/` on both drives. For a cipher drill compare an encrypted file from `vault-cipher/`
against its encrypted source, never the unlocked view.

## What verification covers

- Restic encrypts home snapshots. Nightly `check` validates repository structure and reads one of 30
  pack subsets, rotating by date. Missed days can leave gaps. `check --read-data` reads every pack.
  Neither proves the exclusion list is right or that live files were unchanged during the backup.
  Home bytes are uncompressed additions. `would-delete` counts removed files between snapshots;
  no snapshot expires automatically.
- Rsync checks the full encrypted store and just the planned media transfers by checksum after copying.
  Files with the same size and timestamp can escape media change detection. Destination-only files
  remain in place. The logs count them without listing paths. Changed cipher files have dated prior
  copies; changed media files are replaced in place and counted. No automatic pruning runs.
- Mount UUIDs and regular marker files prevent accidental writes to an absent or wrong drive. They
  don't authenticate a hostile disk. Don't move mounts or edit backup trees while a job runs.

Run `python3 -B -m unittest discover -s backup` for scratch tests. These use real rsync and a restic double.
