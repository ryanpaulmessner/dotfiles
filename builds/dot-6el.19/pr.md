## Summary

Six optional tool configs nothing reads, as picked by the owner (dot-q-781e67145f24f2c2).

```diff
-config/cargo/config.toml     # Cargo never reads ~/.config/cargo
-config/go/env.zsh            # never sourced
-config/python/pip.conf       # pip does not look in ~/.config/python
-config/zinit/github.zsh      # never sourced; would export credentials
 taskfiles/dotfiles.yml (link task)
+  skip go on every platform   # ignored Go telemetry can still sit in config/go
+  Omarchy also skips carapace and pg_format (files stay for macOS)
```

No package is installed or removed. `taskfiles/rust.yml`, `zinitrc`, `config/carapace`, `config/pg_format` and `.gitignore` are unchanged.

## Try it

After merge, these links dangle or are no longer wanted on this machine. Each line removes only a symlink that points at the dotfiles checkout:

```sh
retire_link() {
  local link="$HOME/.config/$1"
  [ -L "$link" ] && [ "$(readlink "$link")" = "$HOME/dev/dotfiles/config/$1" ] && unlink "$link"
}
for t in cargo python zinit go carapace pg_format; do retire_link "$t"; done
```

## Evidence

- **Before:** the link task planned `cargo`, `go`, `python`, `zinit`, `carapace` and `pg_format` on Omarchy.
  **After:** the task's own shell block, run in a scratch tree with a scratch HOME and `ln` stubbed out, plans for Omarchy `bat devserve gh-dash ghostty herdr herdr-app herdr-core nvim ripgrep starship tmux yamllint zsh`; for macOS the same plus `btop carapace hammerspoon lazygit pg_format` (and `wezterm` on the old base, removed by pull request 50).
- No reference to the removed files remains outside tickets, sessions and the changelog (`git grep` returns nothing).
- `task ci:run`: `✅ All CI checks passed`, re-run by the coordinator.
- **Not verified:** macOS; the live `~/.config` (the build did not read it).

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Three links dangle on this machine until removed by hand. Nothing loaded these files, so no tool changes behaviour.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
