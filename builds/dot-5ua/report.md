# dot-5ua — Omarchy theme follow

Branch `feat/dot-5ua-theme-follow`, commit `349430f3c8bae30cffd1b06a99c4f4d27f22f900` on `109789d`. Local only. No ticket changes. Manual visual check outstanding.

## Decisions

- The base already used named tmux colours and loaded the modern Omarchy spec. `config/tmux/tmux.conf` keeps the same status fields and layout. Active borders are blue rather than indistinguishable from inactive ones, selection is black on blue, and the clock and online indicator no longer put accent text on another accent or muted background. Shared across hosts: Tokyo Night terminals supply their own palette, so there is no second set of styles to maintain.
- `config/nvim/lua/plugins/omarchy-theme.lua` gates on `/usr/share/omarchy`. Installed `omarchy-theme-set` swaps `~/.local/state/omarchy/current/theme`; the brief's `~/.config/omarchy/current/theme` is used only if the state directory is absent. LazyVim owns the Moon default and applies the staged spec over it. `tokyonight.lua` no longer applies a second scheme. `lualine/setup.lua` keeps the custom Moon look for Moon and uses auto plus native highlights otherwise.
- No live Neovim reload. Omarchy runs a generic `theme-set` shell hook, not a Neovim plugin reload. Switching may introduce a plugin that isn't loaded or installed. Reopen Neovim; no hook, server discovery or remote commands added.
- The p10k acceptance line is obsolete. Starship already uses the terminal's 16 named colours in `config/starship/starship.toml`; Ghostty includes Omarchy's palette. Neither needed edits.

## Evidence

- Isolated HOME/XDG, tmux 3.8 private `-L themetest -f <worktree>/config/tmux/tmux.conf`. Combined `show -g` and `show -gw`: no hex or `colour16`–`colour255`. Status/message/command blue/default; mode black/blue; borders brightblack and blue; window and active window default; tabs white/brightblack and black/brightwhite. Only that server was killed. TPM copied; third-party status substitutions not visually tested.
- Headless Neovim with a scratch copy of the worktree config and installed plugins, Lazy update checks and missing installs disabled. Before: config-only Latte returned Moon. After: config-only Latte → `catppuccin-latte auto`; modern directory missing neovim.lua → `tokyonight-moon tokyonight-moon`; modern stock specs → `tokyonight-night auto`, `catppuccin-latte auto`, `catppuccin-mocha auto` (colors_name, lualine theme). All exited 0. Treesitter attempted parser downloads on the initial isolated baseline run; disabled it for the theme probes. Existing opts.jump.float deprecation warning. No tracked lock change.
- `task ci:run` passed (exit 0) with a scratch cache and preseeded lazy.nvim Lua sources. Initial runs scanned scratch dependencies/cache or waited on bootstrap. The nonfatal Lua task prints unrelated plugin errors under `-u NONE`; separate `loadfile` checks passed for all three changed Lua files. Commit hooks passed including CI. A safety guard rejected a compound command containing HOME-based cleanup; no live cleanup performed. Removed only the worktree `.scratch` test directory. Only pre-existing `.pi/` remains untracked.

## Ryan: after merge

1. In Ghostty, start tmux with the merged config or reload once via prefix + r. Split panes, create two windows, leave the Starship prompt visible in a Git repo. Check the active border, tabs, session, hub, prefix, battery, time, online and mode fields where available.
2. Switch between Tokyo Night and Catppuccin Latte in Omarchy without restarting Ghostty or reloading tmux. Confirm existing prompt segments and tmux recolour and remain readable. Check copy selection and the prefix + : command message. Restore your preferred theme.
3. Open a file in a fresh Neovim after each switch. Check `:echo g:colors_name` for `tokyonight-night` and `catppuccin-latte`; inspect syntax, active/inactive winbars, status line and diagnostic colours. On a non-Omarchy host expect `tokyonight-moon` (not run on another OS).
