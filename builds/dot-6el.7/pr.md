## Summary

tmux becomes a small fallback under Herdr: the pane controls, vi copy, mouse and the two pickers stay; eleven plugins and their settings go.

```diff
 config/tmux/tmux.conf            # 408 lines changed, about half the size
   kept   both prefixes (Ctrl-S, Ctrl-Z), smart h/l column navigation, splits,
          swap, resize, zoom, window tree, reload, vi selection, mouse, terminal palette
   kept   plugins: tpm, tmux-ff (P, Alt-Shift-P), extrakto (F); loaded only if TPM is installed
-  plugins: sensible, online-status, sessionist, copycat, yank, prefix-highlight,
-           better-mouse-mode, mode-indicator, open-nvim, thumbs, battery
-  startup cloning of TPM, hub, 5 second status refresh, Windows clipboard branch
+  clipboard: pbcopy on macOS, wl-copy on Wayland, tmux buffer otherwise (y, Enter, mouse drag)
-config/zsh/tmux.zsh              # PATH entry for the removed open-nvim plugin
 taskfiles/tmux.yml               # plugin update passes `all` (was the invalid `app`)
```

Status line is now session name, window list and a clock. KEYBINDINGS.md, README and the roadmap match.

## Try it

With this branch's config linked and plugins installed, start a separate server so your sessions are untouched:

```sh
tmux -L fallback-check new -s try
```

Prefix is Ctrl-Z or Ctrl-S. `v`, `s`, `h`, `l` should land top right; `c` then `Tab` returns; `P` picks windows; `F` then Tab inserts text from the screen. Drag a word and paste it in another app. `tmux -L fallback-check kill-server` from outside removes only that server.

## Evidence

- **Before:** 14 plugins, TPM cloned at startup, copy went through the yank plugin.
  **After:** on throwaway servers with a scratch HOME (tmux 3.8, Omarchy) the config loads with and without plugins and with no diagnostics; both prefixes pass through; split, navigate, swap, resize, zoom, tree, reload and vi selection checked by driving a PTY; `y`, Enter and mouse drag each put the selection in both the tmux buffer and `wl-paste`.
- `task tmux:sync` in the scratch environment installs and updates exactly `tpm`, `tmux-ff`, `extrakto`.
- The coordinator loaded the config on a private socket (no errors) and read the whole file. `task ci:run`: `✅ All CI checks passed`, re-run by the coordinator.
- **Not verified:** no screenshot of the new status line: capturing one means opening a terminal window on the owner's desktop while he works, so the Try it steps stand in for it. macOS and `pbcopy`. A real mouse on a real desktop. Running tmux servers keep removed bindings until restarted.

## Merge Danger

**Door:** two-way

**Blast Radius:** tmux

The live `~/.config/tmux` links to this file, so a new tmux server picks the change up immediately after merge. Installed copies of the removed plugins stay on disk until `task tmux:plugins:clean`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
