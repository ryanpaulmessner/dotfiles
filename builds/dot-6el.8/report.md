# dot-6el.8 — ready for coordinator review

Branch `refactor/dot-6el.8-retire-windows-wezterm`, base `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`. The first report's missing-parent blocker is resolved. The coordinator supplied the epic and authorized committing it with the ticket. The owner's later Mac decision supersedes the initial no-cask instruction: **Homebrew installs Ghostty**. No push, PR, ticket status change or deployment.

## Commits

- `310f327` — supplied parent and scope tickets
- `157d7b0` — Windows delivery tasks, WSL font exception, screenshot, performance and clipboard guides removed
- `78b32dd` — removed WezTerm config, skip entry, cask, lock entry, keys and documentation; added Ghostty to Brewfile
- `89c07eb` — removed Ubuntu detection, dispatch, doctor branch, bootstrap, apt tasks and Linux asdf install fallback. Unsupported hosts now stop before shared setup.
- `9b7b937` — limited platform guidance to Omarchy and macOS

## Standards

Reviewed `git diff 7fa905d...HEAD` against repo instructions. `git diff --check` clean. All five commits passed hooks. The initial missing parent and a dprint check on setup.sh were corrected and checks rerun without bypass. `docket check`: valid, no errors, five unrelated stale go-mark warnings. Tracked worktree clean; pre-existing untracked `.pi/` untouched.

## Spec

- `rg --hidden -in 'wsl|clip\.exe|/mnt/c|wezterm|\bapt\b'` outside history, Git/harness metadata and `config/tmux/tmux.conf` returned only `agents/claude-hooks/block-sensitive-commit.sh:94`. **Explicit exemption confirmed by t1:** keep the `/mnt/c` profile-path leak check on both platforms. Session files are unchanged; retired index entries link to the sessions folder.
- Ubuntu CI needs **no apt task**. Workflows call `task --list` and `bash -n setup.sh`, not the installer. All nine Ubuntu jobs, the Mac job and `taskfiles/ci.yml` unchanged. Hosted jobs not run locally.
- `task --list` exit 0, 92 lines, includes `brew:sync`, `pacman:sync`, `mise:sync`, no apt or WezTerm tasks. Read-only Python probe checked actual list assignments and whole-word membership against `config/*`: `skip btop hammerspoon lazygit`; `replace ghostty nvim tmux herdr herdr-app herdr-core`. Mac starts with empty lists and Ghostty is a link candidate. No symlink task executed.
- `bash -n` passed for setup and remaining installer scripts. Sourced detector returned `omarchy` here, `darwin` with simulated uname, `unsupported` with the Omarchy marker test stubbed false. No setup, install, sync or package operations.

## Risk

`task doctor` exit 0: `Omarchy detected`, `All critical checks passed!`. `zsh -ic 'echo ok'` → `ok`; Git email lookup exit 0. Those inspect the live environment, not newly deployed links. `zsh -n zinitrc` passed; comparing non-comment lines with base confirmed identical shell, Ghostty and touched Neovim settings. tmux.conf, both remaining platform scripts, CI, sessions and safety hooks have no diff. Kept tmux-256color terminfo, font downloads, executable guard, image path setting, clipboard and batcat capability checks, Darwin asdf and Omarchy mise/pacman.

[Homebrew cask API](https://formulae.brew.sh/api/cask/ghostty.json) returned token `ghostty`, macOS >=13. The lock already listed Ghostty; only its obsolete entry was removed, no regeneration. Darwin still calls `task brew:sync` → `brew bundle`. No Mac available to verify installation, linking, startup, rendering, shortcuts or clipboard. Existing real Mac config directories are still left alone with a warning. Existing WezTerm packages are not uninstalled and links into the removed folder may dangle after rollout. No live migration attempted.

## Try it

In the build checkout on Omarchy:

```sh
task --list
task doctor
zsh -ic 'echo ok'
task ci:run
```

Expect Brew, pacman and mise tasks, no apt or WezTerm tasks, a green doctor summary, `ok` and green CI. On a Mac running 13+ after an approved install, check `brew list --cask ghostty` and `readlink ~/.config/ghostty`, then launch Ghostty and try a new tab, split and clipboard round trip.

## Final `task ci:run` tail (exit 0)

```text
Ran 10 tests in 3.500s

OK
...........
----------------------------------------------------------------------
Ran 23 tests in 6.836s

OK
✅ All CI checks passed
```
