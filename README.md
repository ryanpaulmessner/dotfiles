```
                     ▓█████▄  ▒█████  ▄▄▄█████▓  █████▒██▓ ██▓    ▓█████   ██████
                     ▒██▀ ██▌▒██▒  ██▒▓  ██▒ ▓▒▓██   ▒▓██▒▓██▒    ▓█   ▀ ▒██    ▒
                     ░██   █▌▒██░  ██▒▒ ▓██░ ▒░▒████ ░▒██▒▒██░    ▒███   ░ ▓██▄
                     ░▓█▄   ▌▒██   ██░░ ▓██▓ ░ ░▓█▒  ░░██░▒██░    ▒▓█  ▄   ▒   ██▒
                     ░▒████▓ ░ ████▓▒░  ▒██▒ ░ ░▒█░   ░██░░██████▒░▒████▒▒██████▒▒
                     ▒▒▓  ▒ ░ ▒░▒░▒░   ▒ ░░    ▒ ░   ░▓  ░ ▒░▓  ░░░ ▒░ ░▒ ▒▓▒ ▒ ░
                     ░ ▒  ▒   ░ ▒ ▒░     ░     ░      ▒ ░░ ░ ▒  ░ ░ ░  ░░ ░▒  ░ ░
                     ░ ░  ░ ░ ░ ░ ▒    ░       ░ ░    ▒ ░  ░ ░      ░   ░  ░  ░
                       ░        ░ ░                   ░      ░  ░   ░  ░      ░
                     ░
```

<p align="center">
  <b>:sparkles: Ryan's Dotfiles :sparkles:</b>
</p>

<br />

### Thanks for dropping by!

This is my personal collection of configuration files.

> **The Ship of Theseus of Dotfiles**
>
> Born from [thoughtbot's](https://github.com/thoughtbot/dotfiles) original dotfiles (Dan Croak, Joe Ferris, Derek Prior, Mike Burns, and crew), forked and extensively rebuilt by [Dorian Karter](https://github.com/dkarter/dotfiles), and now thoroughly customized for my workflow.
>
> With 61 contributors and counting, this repo is less of a fork and more of a lineage. The original thoughtbot foundation is still in there somewhere... I think? 🤔⚓

Here are some details about my setup:

- **OS**: [Omarchy](https://omarchy.org/) or macOS
- **Shell**: [zsh](https://www.zsh.org/) with [zsh-vi-mode](https://github.com/jeffreytse/zsh-vi-mode) for vim-like editing
- **Terminal**: [Ghostty](https://ghostty.org/) with [shared settings](./config/ghostty/). Homebrew installs it on macOS 13 or later.
- **Term Prompt**: [Starship](https://starship.rs)
- **Terminal Multiplexer**: [Tmux](https://github.com/tmux/tmux)
- **Shell History**: [zsh-histdb](https://github.com/larkery/zsh-histdb) — SQLite-based command history
- **Automation**: [Task](https://taskfile.dev/) — Modern task runner for all operations
- **Version Management**: [mise](https://mise.jdx.dev/) on Omarchy, [asdf](https://asdf-vm.com/) on macOS, both reading `.tool-versions`
- **Editor**: [Neovim](https://github.com/neovim/neovim/) (nightly)
  - Built-in LSP with [Mason](https://github.com/williamboman/mason.nvim) for tool management
  - [blink.cmp](https://github.com/saghen/blink.cmp) — Ultra-fast completion with native Rust core
  - [tree-sitter](https://github.com/nvim-treesitter/nvim-treesitter) — Advanced syntax highlighting
  - [tokyonight](https://github.com/folke/tokyonight.nvim) — Color theme (shared with tmux)
  - [snacks.nvim](https://github.com/folke/snacks.nvim) — Picker, dashboard, and UI framework
  - [oil.nvim](https://github.com/stevearc/oil.nvim) — File explorer as a buffer
  - [Claude Code](https://github.com/coder/claudecode.nvim) — AI coding assistant integration
  - [avante.nvim](https://github.com/yetone/avante.nvim) — AI chat and edits in the editor
- **Modern CLI Tools**: [ripgrep](https://github.com/BurntSushi/ripgrep), [fd](https://github.com/sharkdp/fd), [bat](https://github.com/sharkdp/bat), [fzf](https://github.com/junegunn/fzf), [zoxide](https://github.com/ajeetdsouza/zoxide), [lazygit](https://github.com/jesseduffield/lazygit)
- **Git Workflow**: [Conventional Commits](https://www.conventionalcommits.org/), [Lefthook](https://github.com/evilmartians/lefthook)

## Screenshots

### macOS
<img src="./screenshot_darwin.png" alt="macOS Screenshot" width="100%">

Feel free to "steal" anything you want, and if you have a question please open an issue.

---

## Unified Window/Pane Management

Vim and tmux use the same pane commands with different prefixes:

| Operation   | Vim                | tmux               | Purpose               |
|-------------|--------------------|--------------------|-----------------------|
| Navigate    | `Ctrl+W hjkl`      | `Ctrl+S hjkl`      | Move between panes    |
| Swap/Move   | `Ctrl+W HJKL`      | `Ctrl+S HJKL`      | Rearrange layout      |
| Resize      | `Ctrl+W Ctrl+hjkl` | `Ctrl+S Ctrl+hjkl` | Adjust dimensions     |
| Zoom        | `Ctrl+W z`         | `Ctrl+S z`         | Maximize/restore      |
| Equalize    | `Ctrl+W =`         | `Ctrl+S =`         | Equal sizes           |
| Rotate      | `Ctrl+W r/R`       | `Ctrl+S R`         | Cycle positions       |
| Last Active | `Ctrl+W ;`         | `Ctrl+S ;`         | Jump to previous pane |

**Pattern**: More modifiers = more permanent changes
- `hjkl` → navigate (temporary)
- `HJKL` → swap (layout change)
- `Ctrl+hjkl` → resize (dimension change)

In tmux, `Ctrl+Z` also works as the prefix. Repeat either prefix to send it through. `Prefix Tab` returns to the last window and `Prefix w` opens the tree. In copy mode, `y`, `Enter` and mouse release save the selection in tmux and copy it with `pbcopy` on macOS or `wl-copy` on Wayland when available.

Tmux starts without plugins. To install TPM and both plugins, run `task tmux:plugins:install` from the dotfiles directory **inside tmux**. Use `Prefix P` for windows, `Prefix Alt+P` (uppercase P) for panes and `Prefix F` to extract output. Run `task tmux:sync` inside tmux to install, update and clean plugins.

For a complete keybindings reference, see **[KEYBINDINGS.md](./KEYBINDINGS.md)**.

---

# Dependencies

All dependencies are automatically installed using a two-phase approach:

## 1. Bootstrap Phase: OS-Specific System Packages

Platform-specific installers ([installer/platforms/](./installer/platforms/)) handle system package installation:

**macOS** ([darwin.sh](./installer/platforms/darwin.sh)):
- Installs Homebrew (if needed)
- Runs `brew bundle` using [Brewfile](./Brewfile)
- Installs Ghostty via Homebrew and uses asdf for `.tool-versions`. This setup is unverified on a Mac.
- Configures macOS-specific settings (key repeat, TouchID, etc.)

**Omarchy** ([omarchy.sh](./installer/platforms/omarchy.sh)):
- Installs Task (if needed)
- Runs `task pacman:sync` using [taskfiles/pacman.yml](./taskfiles/pacman.yml)
- Makes Ghostty the default terminal
- Uses Omarchy's mise for `.tool-versions` (`task mise:sync`) instead of asdf

On Omarchy the dotfiles replace only Omarchy's Neovim config (the original is moved to
`~/.config/nvim.bak.<timestamp>`). Ghostty and tmux keep their real config folders: a small entry file in
each loads the linked settings from this repo, so Omarchy's own refresh keeps working. Omarchy's btop and
lazygit config are left alone. Run `task dot:plan` to preview every link and copy without changing anything;
[docs/config-links.md](./docs/config-links.md) has the details. Ghostty's font and size
come from [config/ghostty/house.conf](./config/ghostty/house.conf), so `omarchy font set` and
`omarchy display text size` do not change them; Ghostty still follows the Omarchy theme.

Also in this repo for Omarchy: a nightly, verified backup job with a guided first run
([backup/README.md](./backup/README.md)), and the guard hooks that Claude Code and pi agents run under
([agents/README.md](./agents/README.md)). Pi's harness settings (default model and provider, theme, startup
and changelog display) come from [agents/pi/settings.json](./agents/pi/settings.json), merged by `task pi:settings`.
macOS uses [settings.mac.json](./agents/pi/settings.mac.json) there instead.

On both platforms, `task dot:dispatch-recheck-enable` runs the dispatch skill's `recheck.py` watcher as a user
service: systemd on Omarchy, launchd on macOS. It wakes a repo's coordinator when held or waiting work clears.
Install the skills repo first; the task refuses without the script. `install` and `sync` never enable it, and
`task doctor` warns until it is installed, then fails if it stops running.

**Key Pattern:** Every platform uses a declarative package list for consistency:
- macOS: `Brewfile` → `brew bundle` (via `task brew:sync`)
- Omarchy: `taskfiles/pacman.yml` → `task pacman:sync`

This parallel structure makes it easy to maintain OS-specific dependencies while keeping the orchestration phase cross-platform.

## 2. Orchestration Phase: Tools and Configuration

Task automation ([Taskfile.dist.yml](./Taskfile.dist.yml)) handles cross-platform setup:
- Symlinks dotfiles to home directory
- Installs language runtimes via asdf/mise
- Configures Neovim, tmux, zsh, etc.
- Sets up shell plugins and completions

Run `task -l` to see all available installation tasks.

Gotchas for NeoVim setup:

- requires [fd](https://github.com/sharkdp/fd) >= 8.4 (install from brew)
- Tools such as formatters, LSPs, linters are automatically installed via
  `:Mason`, if one of the deps is not installing make sure to open `:Mason` to
  see the full error message.
- Make sure to run `:checkhealth` to know if you are missing anything

# Installation

Easy..

```sh
git clone git@github.com:rpmessner/dotfiles.git
```

Cd into the dotfiles dir: `cd dotfiles`

```sh
./setup.sh
```

I don't recommend using other people's dotfiles, at least not when you're just starting with Vim.. these are customized to my personal taste and preferences, and are subject to change at any time. Instead consider using [LazyVim](https://www.lazyvim.org/), which is a modern, well-structured Neovim starter config that's easy to extend and customize.

## Ended up cloning anyway?

These dotfiles can change without warning. Review the Git history before updating your fork. The [changelog](./CHANGELOG.md) covers past releases only.

---

# Usage

After installation, the dotfiles use [Task](https://taskfile.dev/) for automation and maintenance.

## Common Commands

### `task install`
Complete installation of all dotfiles, tools, and configurations. This is automatically called by `setup.sh` but can be run independently:
```sh
task install
```

Use this when:
- Setting up on a fresh machine (after `setup.sh` bootstrap)
- Major version updates or system changes
- You've modified the Taskfile installation logic

### `task sync`
After pulling changes, run this from the checkout:
```sh
task sync
```

Sync relinks configs, updates tools from `.tool-versions`, installs Git hooks and restores pinned Neovim plugins.
It also runs the package task for your platform: `brew:sync` on macOS or `pacman:sync` on Omarchy.

### `task -l`
List all available tasks and their descriptions:
```sh
task -l
```

Shows specialized tasks like:
- `task nvim:commit` - Sync Neovim plugin lockfile
- `task ci:run` - Run the commit checks
- `task ci:push` - Run the full pre-push checks, including all guard tests and a gitleaks history scan
- `task ci:editorconfig:lint` - Check EditorConfig separately (existing files fail)
- `task shell:lint` - Lint shell scripts
- And many more...

## Command Comparison

| Command | System packages | Tools and configuration | Use case |
|---------|----------------------------|------------------------------|----------|
| `./setup.sh` | ✅ Runs platform installer | ✅ Full installation | Fresh machine setup |
| `task install` | Runs platform package tasks | Full installation | Re-run after bootstrap |
| `task sync` | Runs platform package tasks | Updates tools and relinks configs | After `git pull` |

**Platform-specific sync tasks:**
- `task brew:sync` - Update macOS Homebrew packages (macOS only)
- `task pacman:sync` - Install missing Omarchy packages (Omarchy only)
- `task mise:sync` - Install the `.tool-versions` tools with mise (Omarchy only)

For more details on the bootstrap architecture, see [installer/README.md](./installer/README.md).

---

# Development

- The `commit-msg` hook checks commit messages against Conventional Commits.
- The `pre-push` hook runs `task ci:push`. Install `uv` for `uvx`, which fetches codespell on first use.
- `task install` and `task sync` install the Git hooks. Run `task doctor` to check them.
- GitHub CI runs only when you start it from **Actions → CI → Run workflow**.

---

## FAQ

<details>
<summary>Q: Why are things named without a dot at the beginning?</summary>
A: It makes it easier to include files in this repo if they are not named
exactly how they would be when symlinked over (I symlink the files here to my home
directory).  e.g. if I want to include the global `.gitignore` in this repo it
will override this repo's `.gitignore`.
</details>
