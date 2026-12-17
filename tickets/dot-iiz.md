---
id: dot-iiz
title: "Put ~/.local/bin on PATH for every zsh (zshenv)"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in PR 103 (ee179b1). Desktop already had ~/.local/bin in every zsh; the Mac's fork took upstream at efaa966. Verified on the Mac: non-interactive zsh finds ~/.local/bin/hc, docket coordinator --json works in a bare env, interactive zsh starts cleanly."
---

## For you
On the Mac, commands run over SSH without a login shell can't find `hc`, so docket there reports Herdr offline and hides Focus and Start. After this change every zsh on both machines finds `~/.local/bin`, and the order of your interactive PATH stays as it is today.

## Why now
You accepted this stopgap on docket question docket-q-614062b06d4e4dab (ticket docket-v2q.4); the docket coordinator asked for it on 2026-12-17. Docket's own fix still goes ahead.

What the coordinator found (read-only):
- Mac, `env -i HOME=$HOME /bin/zsh -c 'command -v hc docket'`: docket found in `~/.cargo/bin` (zshenv adds it), `hc` missing. PATH there is only what `zshenv` sets; `~/.local/bin` comes from `zshrc` (line 45), which non-interactive shells skip.
- Desktop: the same command finds both, because Omarchy's env-bootstrap (sourced by `zshenv`) already adds `~/.local/bin`. A command run on the desktop through the Mac's Herdr (`hc exec --on desktop`) also finds both and `docket coordinator --json` lists live coordinators. SSH runs remote commands through the login shell (zsh on both), which always reads `~/.zshenv`, so `zshenv` is the right layer; no sshd or Herdr change is needed.
- The Mac's dotfiles checkout tracks a different remote; it needs this change pulled there before it takes effect.

## Touches
`zshenv` (and `zshrc` only if needed to keep interactive order): add `$HOME/.local/bin` to PATH in every zsh, idempotent, never duplicated, using the existing `path_prepend`/`path_append` helpers.

## Leaves alone
sshd configuration, Herdr, `~/.zshenv.local`, other PATH entries. zsh files stay unformatted.

## How to check
- Mac and desktop: `env -i HOME=$HOME zsh -c 'command -v hc'` prints `~/.local/bin/hc`; PATH contains `~/.local/bin` once.
- Interactive `zsh -ic 'echo $PATH'` on both machines lists the same entries in the same order as before the change (compare before and after), and `zsh -ic 'echo ok'` starts cleanly.
- From the desktop: `hc exec --on work_mac` running a non-login zsh finds `hc` after the Mac pulls.

## Risk or cost
Low. Every new shell on both machines reads this file; a mistake could reorder PATH so a different binary wins, which the before/after comparison catches.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Deferred by request
- 2026-12-17 user: Merged in PR 103 (ee179b1) and live on the desktop; the Mac's checkout tracks another remote and needs the change.
- 2026-12-17 user: 2026-12-17: tried the upstream merge into the Mac's fork myself (owner chose that on dot-q-00a50d96b6a13a38). The merge was clean, but the fork's commit hook failed 35 guard tests on macOS, so I undid it; the Mac is unchanged at 8b26d3c. Now blocked by dot-krt.
