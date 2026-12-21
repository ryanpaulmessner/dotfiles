# Herdr customization

`herdr-app` with herdr-core (`hc`) is primary. The old `herdr` multiplexer is unused. tmux is separate.
Herdr owns live terminals, spaces and keys; docket owns tickets.

Dotfiles tracks `settings.json`, `keys.json` (Ctrl-S opens `leader`), these notes and the `leader` and `copy` mods.
On macOS, `keys.json` and `settings.json` link to the tracked `keys.mac.json` and `settings.mac.json`.
Clone shipped layouts and mods before editing. Allow-list personal layouts, mods and themes by name in the relevant
`.gitignore`. Review `programs.json`, core `config.toml` and `templates/*.md` for private values before adding them.
