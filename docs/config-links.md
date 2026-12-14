# Move terminal configs out of linked directories

**Owner only. Keep Herdr open.** Run from the updated main checkout, including from a Herdr terminal.
Leave the app and core running. Avoid editing settings or running install or sync during the move.

1. Run `task dot:plan` and `git status --short --untracked-files=all -- config`. Review any local state,
   especially `config/ghostty/config.local` and `config/tmux/plugins/`. Old ignore rules are gone: **do not
   stage these files**. Compare live settings and keys with the tracked versions. The tracked versions win.
2. On Omarchy, run this block. It leaves real directories alone, including the stock `herdr` directory. It
   copies old linked Ghostty and tmux directories (including local overrides and plugins) to real directories
   and saves the original links and snapshots outside Git. Neither platform manages the unused `herdr`
   multiplexer anymore. The block saves a stale link to its deleted repo folder, not the stock config.
   Stop on any error. If the app directory, its `mods` parent or core is a link, report that unexpected
   layout instead of moving a running service's directory.

```bash
bash <<'BASH'
set -eu
repo=$(pwd -P)
cd "$HOME/.config"
for path in herdr-app herdr-app/mods herdr-core; do
  if [ -L "$path" ]; then echo "Unexpected directory link: $path" >&2; exit 1; fi
done
backup=$(mktemp -d "$HOME/config-links.XXXXXXXX")
echo "Keep this backup: $backup"
if [ -L herdr ]; then
  [ "$(readlink herdr)" = "$repo/config/herdr" ] || exit 1
  mv herdr "$backup/herdr.link"
fi
for path in ghostty tmux; do
  [ -L "$path" ] || continue
  cp -a "$path/." "$backup/$path.snapshot"
  mv "$path" "$backup/$path.link"
  cp -a "$backup/$path.snapshot" "$path"
done
BASH
```

3. Run `bash scripts/config-files.sh link` from the checkout. This changes only the planned files and old
   mod links. The same helper runs first in `task dot:symlink`. It never swaps the app folder or socket.
   On Omarchy it prepares complete `copy` and `leader` directories for old links into this checkout, then
   atomically exchanges each link for its directory. It exchanges existing app files individually too.
   This requires GNU `mv --exchange --no-copy` and a filesystem supporting exchange. If it fails, stop and
   retain the printed backup directory; don't unlink files by hand.
4. Compare saved keys and settings in the printed `~/.config/herdr-backup.*` directory. Other changed
   files get sibling `.bak.<timestamp>` backups. Verify local overrides and plugins survived in their real
   directories, then move leftover untracked state out of Git into the backup. Never move tracked files.
5. Run `task doctor`. Expect the Herdr app, Ghostty and tmux config check to pass. Check Ghostty splits and
   the tmux prefix in a new session. In the same Herdr window try the leader key, change one setting and run
   `git status --short -- config` and `bash scripts/config-files.sh check`. Expect only `settings.json` to
   change. Restore the setting. If Herdr replaces the link, preserve the changed file and report it before
   relinking.

Omarchy refresh copies over regular Ghostty and tmux entry files, not their linked house configs. After a
refresh, compare any local changes and rerun the helper to restore the entry files. Herdr refresh skips linked
keys. macOS links Ghostty and tmux files directly. The legacy mod directory exchange is Omarchy-only.
