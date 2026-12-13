# dot-oqs — ready for coordinator review

Branch `feat/dot-oqs-work-fork-port`, base `fa6e5e8`. Two commits, both hooks passed; no push. Only pre-existing untracked `.pi/` remains.

## Standards

No findings. Reviewed `git diff fa6e5e8...HEAD`: one standalone Python test following the scratch task pattern and one tmux server option. No live reload, identity, shell, editor or Herdr changes. `git diff --check` and `docket check` passed.

## Spec

No findings against the narrowed scope confirmed by t1.

- `765a4ce` adds `scripts/test-dotfile-symlink.py`. The missing-source guard already landed in `e224474`, including a realpath failure check. No installer rewrite needed.
- `4c8cee0` appends the fork's `xterm-ghostty` capabilities in `config/tmux/tmux.conf`. Automatic rename was already off.
- Master already has shared Ghostty includes, local overrides and most Ctrl+Space bindings. No macOS appearance, clipboard, leader or key changes. No Gas City unalias; `gct` already exists in `aliases`.
- WezTerm and Windows delivery untouched per coordinator. For dot-6el, decide Windows sync separately: retire `taskfiles/wezterm.yml`, its root and internal includes and install/sync calls. Before removing the config, check existing home/Windows links and preserve any needed copy. If retiring WezTerm everywhere, remove `config/wezterm/wezterm.lua`, Omarchy skip entry, Brewfile cask/lock entry, dprint exclusion; update README, KEYBINDINGS, AGENTS, Ghostty/tmux/nvim comments and current clipboard instructions. Decide Ghostty cask separately; preserve historical records.
- Other fork candidates not ported: nearest-column tmux pane navigation, simple git push default, Claude alternate-screen preference, pi extended-keys warning shim, Ghostty review/plan notes. No work identity, socket settings, role, fork tickets or spelling exceptions imported.

## Risk

No findings. Data-loss check: `python3 scripts/test-dotfile-symlink.py` copies `Taskfile.dist.yml` and `taskfiles/` into a disposable repo with fixture files and directories, runs `task --silent dot:symlink` there with only PATH and temporary HOME, then checks the filesystem. Substituting `git show e224474^:taskfiles/dotfiles.yml` in a disposable copy failed with `AssertionError: lost local .aliases`. Current task: `PASS: missing sources, real home file, correct link, wrong link`. A missing source leaves an existing file intact and creates no dangling link when absent. A present source still replaces a real file as before; correct and wrong links end up on the intended source. This test runs separately from CI.

Private tmux 3.8 server: scratch HOME, TPM stubbed with true to prevent bootstrap, `tmux -S <scratch>/sock -f <checkout>/config/tmux/tmux.conf new-session -d -s check 'exec /bin/sh'`. Attached PTY clients and read `#{client_termname} #{client_termfeatures}`:

```
xterm-ghostty bpaste,ccolour,clipboard,hyperlinks,cstyle,focus,overline,RGB,strikethrough,sync,title,usstyle
xterm-256color bpaste,ccolour,clipboard,cstyle,focus,RGB,title
```

Detached clients and shut down only the scratch server. No GUI windows opened. Declined to judge visual rendering from PTY evidence. After merge, in real Ghostty start a fresh tmux server, run `tmux display -p '#{client_termname} #{client_termfeatures}'` and check for `sync,hyperlinks,usstyle` (any order). Check an OSC 8 link opens, styled underlines display, and rapid editor redraws don't flicker or stall.

`task ci:run` exited 0 (7, 8, 16 tests). Tail:

```
Ran 16 tests in 2.915s

OK
✅ All CI checks passed
```

Standards 0 / Spec 0 / Risk 0. Ready for review; physical Ghostty rendering remains an owner check.
