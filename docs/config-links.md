# Move terminal configs out of linked directories

**Owner only.** Run from the main dotfiles checkout after updating it. Quit the Herdr desktop app first and
use a separate terminal. Leave herdr-core running. Don't run install or sync during the move.

1. Run `task dot:plan` and `git status --short --untracked-files=all -- config`. Review any local state,
   especially `config/ghostty/config.local` and `config/tmux/plugins/`. Old ignore rules are gone: **do not
   stage these files**. Keep any personal changes to tracked files before proceeding.
2. On Omarchy, run this block. It leaves real directories alone, including the stock `herdr` folder. It copies
   the contents of old directory links (including local overrides and plugins) into real directories, saving
   the original links and a snapshot outside Git. It also handles the old `copy` and `leader` mod links.
   Stop on any error; don't proceed if the app socket is still present.

```bash
bash <<'BASH'
set -eu
cd "$HOME/.config"
test ! -S herdr-app/herdr-app.sock
backup=$(mktemp -d "$HOME/config-links.XXXXXXXX")
echo "Keep this backup: $backup"
for path in ghostty tmux herdr-app herdr-app/mods herdr-app/mods/copy herdr-app/mods/leader herdr herdr-core; do
  [ -L "$path" ] || continue
  name=${path//\//-}
  cp -a "$path/." "$backup/$name.snapshot"
  mv "$path" "$backup/$name.link"
  cp -a "$backup/$name.snapshot" "$path"
done
BASH
```

3. Run `bash scripts/config-files.sh link` from the checkout to change only these files. The same helper runs
   first in `task dot:symlink`. It backs up differing files beside their replacements as `.bak.<timestamp>`.
   Compare any saved settings and keys before reopening the app. Check that local overrides and plugin data
   survived in the real directories, then move any leftover untracked state out of the checkout into the
   backup. Never move tracked files. If a link was already broken, recover its contents from backup first.
4. Run `task doctor`. Expect the Herdr app, Ghostty and tmux config check to pass. Open a new Ghostty window
   and check the split shortcuts. Check the tmux prefix in a new session. Reopen Herdr, try the leader key,
   change a setting and inspect `git status --short -- config` and `bash scripts/config-files.sh check`.
   Expect only `settings.json` to change. Restore the setting. If the app replaces the link, preserve the
   changed file and report it before relinking.

Omarchy refresh copies over regular Ghostty and tmux entry files, not their linked house configs. After a
refresh, compare any local changes and rerun the helper to restore the entry files. Herdr refresh skips linked
keys. On macOS, Ghostty and tmux link their files directly instead of using refresh-safe copies.

Neither platform manages the old `herdr` multiplexer. If `~/.config/herdr` still links to the removed
checkout folder, save that link outside `~/.config` before the loop. Recover any needed config from the
previous Git revision. Leave the stock Omarchy directory alone.
