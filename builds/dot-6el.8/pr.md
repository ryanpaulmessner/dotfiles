## Summary

Windows, WSL, native Ubuntu and WezTerm leave the repo. Supported platforms are Omarchy and macOS; the Mac terminal becomes Ghostty (owner pick).

```diff
 setup.sh
+  unsupported platform -> stop before shared setup installs anything
-  ubuntu) installer/platforms/ubuntu.sh
 installer/lib/detect-os.sh      # darwin | omarchy | unsupported
-installer/platforms/ubuntu.sh
-taskfiles/apt.yml  taskfiles/wezterm.yml
-config/wezterm/wezterm.lua
-docs/wsl2-performance-roadmap.md  docs/clipboard-integration-test.md  docs/NEXT-STEPS.md
-screenshot-wsl2.png
 Brewfile
-  cask 'wezterm'
+  cask 'ghostty'
 taskfiles/dotfiles.yml          # install/sync no longer call apt:sync or wezterm:sync
```

README, KEYBINDINGS, AGENTS.md, the shared `~/dev` AGENTS.md and the roadmap drop the retired platforms. Kept on purpose: the `/mnt/c` leak check in the commit hook, tmux terminfo, fonts, the kubectl executable guard.

## Try it

In `~/dev/dotfiles-winretire`:

```sh
task --list      # brew, pacman and mise tasks; no apt or wezterm
task doctor      # "Omarchy detected", "All critical checks passed!"
zsh -ic 'echo ok'
```

## Evidence

- **Before:** `task --list` included `apt:*` and `wezterm:*`; `setup.sh` dispatched Ubuntu.
  **After:** neither namespace is listed; the sourced detector returns `omarchy` here, `darwin` with a simulated `uname`, `unsupported` with the Omarchy marker stubbed out.
- `rg -in 'wsl|clip\.exe|/mnt/c|wezterm|\bapt\b'` outside history and `config/tmux/tmux.conf` matches only the kept leak check (`block-sensitive-commit.sh:94`). tmux's Windows clipboard branch goes in the dot-6el.7 pull request.
- `task ci:run`: `✅ All CI checks passed`, re-run by the coordinator on 9b7b937. The coordinator read the full diff of the scripts and taskfiles; no findings.
- **Not verified:** anything on a Mac (Ghostty cask install, link, launch). Hosted CI. Existing WezTerm installs are not removed, and a `~/.config/wezterm` link on a Mac will dangle after merge.

## Merge Danger

**Door:** two-way

**Blast Radius:** install

A fresh install on Ubuntu or WSL now stops with "supports macOS and Omarchy only". Expect small conflicts with the sibling pruning branches in `taskfiles/dotfiles.yml`, README, KEYBINDINGS and AGENTS.md; the coordinator resolves them as each merges.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
