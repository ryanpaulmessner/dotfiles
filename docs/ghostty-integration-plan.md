# Ghostty integration plan (parked)

Historical proposal from 2026-06-15. See [the shared config](../config/ghostty/) for current settings.
Omarchy uses Ghostty. On macOS the installer installs Ghostty via Homebrew and links the shared config.

## Goal

Evaluate Ghostty on macOS for rendering speed, keeping the TokyoNight theme, FiraCode Nerd Font
and the Vim/tmux pane commands. Use native tabs and splits rather than sending tmux prefixes:
Ghostty supports both, plus a dropdown quick terminal. Persistent sessions still need a multiplexer.

## Proposed macOS checks

After installation, check that `~/.config/ghostty/config` resolves and that
`config.local` can override the shared settings. Verify the following in a new window:

- Compare font sizes 11 and 17, ligatures and padding. Check the native tab title bar.
- Check zsh shell integration, cursor changes and OSC 133 command notifications.
- Test copy and paste with Command or Ctrl+Shift+C/V and paste with Shift+Insert.
- Try the `ctrl+space>KEY` sequences: `h/j/k/l` for navigation, Ctrl with those keys for resize,
  `s`/`v` for splits, `z` for zoom, `=` to equalize, `c` for a new tab and Tab for the last tab.
- Evaluate scrollback selection for `[` and the global Command+apostrophe quick terminal shortcut.

Revisit native versus tmux splits if copy mode or session persistence gets in the way.
Document verified bindings in [the keybinding guide](../KEYBINDINGS.md).
