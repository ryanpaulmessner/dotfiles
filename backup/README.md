# Routine backup on Omarchy

Run these commands from the repository root. Nothing here mounts a drive or opens the vault.
The two drives each get a home snapshot and a copy of the encrypted store. **The media library is split,
not replicated.** Losing one drive can lose the only backup of some media files.

## First run (owner only)

```sh
backup/first-run.sh
```

The guide asks to read your private settings. If `password_file` still has its placeholder, you can
let the guide set it to `passphrase` beside `config.toml` in the private folder (0700).
Pick the first backup drive by label and size.
Choose a strong passphrase and keep a copy off this machine. Review the exclusions and preview
before you approve the backup. The guide checks both drives and restores a test file from each
before it offers to turn on nightly backups at 03:30.

Answer **no** at any prompt to pause. Run the same command to resume. To stop future runs:

```sh
systemctl --user disable --now routine-backup.timer
```

This leaves the backups intact. Keep the password file. Without the passphrase you can't restore home.

## Setup and troubleshooting

- `task dot:backup-first-run` starts the same guide. Run it as yourself, never as root. If a tool
  is missing, run the install command it prints, then restart the guide.
- The guide expects `${XDG_CONFIG_HOME:-$HOME/.config}/routine-backup/config.toml` (0600).
  For a new machine, use `backup/config.example.toml` as the reference. Use absolute paths, private
  directories (0700) and the UUIDs from `lsblk -f`. Never commit the config or password file.
- The guide checks the mounted drives before creating `.routine-backup` and `home-restic` on each.
  It records progress under `${XDG_STATE_HOME:-$HOME/.local/state}/routine-backup/first-run/` for
  this exact config. If initialization stops halfway or the config changes, inspect the markers and
  repositories. The guide won't adopt or replace an unknown backup.
- `python3 -I backup/routine.py` previews the backup. Review counts, space and exclusions. The home
  preview uses restic. The guide shows up to five unreadable paths, never in the log. If the items
  should belong to you, use `sudo` to take ownership. To skip them instead, add paths relative to
  home to `exclude`. Changing the config starts a new setup record as described above.
  For access errors, inspect the affected directory outside the vault with
  `find . -xdev \( ! -readable -o \( -type d ! -executable \) \) -print`. Fix access before retrying.
- `reserve_bytes` reserves room for home and vault growth on each drive. The default is 32 GiB plus
  the configured size estimates until the repository config exists. Initialization alone removes
  that extra allowance. Allow enough space for the first snapshots even if a job fails.
- `python3 -I backup/routine.py --apply` writes backups. Expect three results per drive and a shared
  media plan, exit 0, no notification, no unreadable items and no failed checks. A failed job does
  **not** stop unrelated jobs. The state directory holds the last 30 logs.
- The guide restores a small `.routine-backup-test-*` file from each home snapshot into memory.
  You can remove the original from home after both checks pass. To check the next scheduled run,
  use `systemctl --user list-timers routine-backup.timer`. The timer catches up when the user
  manager next starts. After updates or changes to `OnCalendar`, reinstall with `task dot:backup-enable`.

## Check and restore one file from each drive

For a later manual drill, set `drive` and `uuid` to the destination mount and UUID, and `pw` to
its password file path. Set `sample` to the absolute path of a small, unchanged regular file included
in the home snapshot. Use a fresh restore directory on each pass. Never restore over the source.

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
