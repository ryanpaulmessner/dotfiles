## Summary

```diff
- On the Mac, commands run over SSH (non-interactive zsh) had no ~/.local/bin on PATH, so docket
- there could not find hc and showed Herdr offline, hiding Focus and Start.
+ zshenv appends ~/.local/bin for non-interactive zsh when it is missing, and marks that it did.
+ An interactive child removes only that marked fallback, so zshrc puts ~/.local/bin where it does today.
```

Stopgap you accepted on docket question docket-q-614062b06d4e4dab (docket-v2q.4); docket's own fix still goes
ahead. The desktop already had ~/.local/bin in every zsh through Omarchy's env-bootstrap, so nothing changes there.

## Try it

After merging, pull dotfiles on the Mac, then from the desktop's docket view of the Mac: Herdr shows online and
Focus and Start are back. On the Mac, `env -i HOME=$HOME /bin/zsh -c 'command -v hc'` prints `~/.local/bin/hc`.

## Evidence

**Before**, Mac-like non-interactive zsh: `command -v hc` finds nothing (coordinator also saw this on the real Mac).

**After**, compared in fresh temporary HOMEs, old file against new:

```text
Mac-like non-interactive  ... /usr/local/bin:~/.cargo/bin:~/.local/bin    (hc found)
Mac-like interactive      identical before and after (~/.local/bin near the front, from zshrc)
Mac-like nested           identical before and after
Omarchy, all three modes  identical before and after
```

- An inherited `~/.local/bin` without the marker is never moved; repeated startup leaves one entry.
- `zsh -ic 'echo ok'` starts cleanly; `git config --get user.email` resolves.
- `task ci:run` and `task ci:hooks` (194 tests) pass.

**Not verified:** the real Mac over SSH and docket's view (needs the Mac to pull this). A launcher that keeps
PATH but drops the `_DOTFILES_LOCAL_BIN_ADDED` marker would keep ~/.local/bin at the end in its interactive shells.

## Merge Danger

**Door:** two-way; revert restores the missing entry in SSH commands on the Mac.

**Blast Radius:** every new zsh on both machines once the checkout is synced or pulled. A mistake would reorder
PATH so a different binary wins; the before/after comparisons cover the three shell modes on both platforms.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
