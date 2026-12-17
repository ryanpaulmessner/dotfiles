# dot-6el.23 — migration leftovers

Commit `1662563cb5a012d6c01886429b85d5b06689c6fc` on `fix/dot-6el.23-migration-moves-leftovers`. No push, PR, live migration, application changes or test terminals. The pre-existing untracked `.pi/` remains. Ticket in progress for coordinator verification and close.

## Try it

After integration, from the updated main checkout, keep Herdr open and run `task dot:migrate-links`. Look for `Backups: ...`, then `Moved config/<path> to <backup>/leftovers/<path>` and `Herdr, Ghostty and tmux files verified.` Run again: `Everything matches; nothing to do.` Check Ctrl+S and change/restore a setting in the same window. CLI only; no browser preview, database, recording or live GUI test.

For today's checkout, the scratch replay printed 18 moves:

```
config/herdr-app/mods/copy/gpui-kit.d.ts
config/herdr-app/mods/copy/jsconfig.json
config/herdr-app/mods/leader/gpui-kit.d.ts
config/herdr-app/mods/leader/jsconfig.json
config/tmux/plugins/extrakto
config/tmux/plugins/tmux-battery
config/tmux/plugins/tmux-better-mouse-mode
config/tmux/plugins/tmux-copycat
config/tmux/plugins/tmux-ff
config/tmux/plugins/tmux-mode-indicator
config/tmux/plugins/tmux-online-status
config/tmux/plugins/tmux-open-nvim
config/tmux/plugins/tmux-prefix-highlight
config/tmux/plugins/tmux-sensible
config/tmux/plugins/tmux-sessionist
config/tmux/plugins/tmux-thumbs
config/tmux/plugins/tmux-yank
config/tmux/plugins/tpm
```

Each plugin moves as a whole Git checkout. No Ghostty leftovers. The real folders retain copies. Old links, snapshots and replaced files still use the same private backup folder.

## Standards

Reviewed `git diff d848e8f1ead3ee5a7fe592b2d04bb32c95e51901...HEAD` against AGENTS.md and the review baseline. Ready. No unresolved findings. Formatting corrected before commit. The coordinator approved root `.gitignore` instead of `.typos.toml` and including ignored leftovers. The plugin-only rule fixed spelling and ShellCheck, but dprint still failed parsing both generated `gpui-kit.d.ts` files, so the two exact paths are excluded too. No per-tool lint changes or nested ignores. No unrelated files changed.

## Spec

Ready against dot-6el.23 and dot-6el.9 with the coordinator's revised scope. `scripts/config-files.sh` checks Git's NUL-delimited untracked entries only under the four old folders after verifying the live files, including on reruns. `docs/config-links.md` documents refusal and backup behavior. The original scratch test failed with a plugin README spelling error after migration, then failed on `tmux/plugins/example` still present with ignores enabled. `scripts/test-herdr-symlink.py` now proves removal rather than unlinking fixture files itself. macOS migration out of scope (Omarchy only).

## Risk

Level 4 proof: actual Task command in scratch HOME. An important file-vs-directory false positive from `diff` was reproduced and fixed with type checks and `cmp` for files. Changed nested checkout, missing copy, link back and wrong type stop without moving the affected original. The socket round trip, continuous reads and unchanged tracked diff passed. Existing exchanges are unchanged. Verification and moves are per entry, not a transaction: concurrent edits may cause a stop; keep the printed backups. `mv --no-copy` refuses cross-filesystem moves. Live GUI behavior left to owner. No open critical or important code findings.

## Final gates

- `python3 scripts/test-herdr-symlink.py`: `PASS: migration task, plugin spelling, verified leftovers, rerun, unexpected links, no-op rerun, live terminal files, plan, live socket round trip, old mod links, backups, state, repeat link, refresh, drift detection, Settings write-through`.
- `task ci:run` standalone and commit hook: `✅ All CI checks passed`. `git diff --check` clean. Main `docket check`: valid, no errors, five existing stale go warnings.
- Disposable clone at the commit populated with copies of all 18 main checkout entries: `task ci:run` → `✅ All CI checks passed`; scratch HOME `task dot:migrate-links` → 18 moves; `git ls-files --others -- config` empty, `git diff --exit-code` clean; rerun → `Everything matches; nothing to do.`; `task ci:run` → `✅ All CI checks passed`.
- Original absolute `typos --config <worktree>/.typos.toml --format brief /home/rpmessner/dev/dotfiles` on unchanged main exits 2 (41 plugin findings; also misses existing relative excludes). That command cannot see the new root `.gitignore`. A read-only `bwrap` view of main with worktree `.gitignore` and unchanged `.typos.toml` mounted over their counterparts, cwd main: `typos --config .typos.toml --format brief .`, `task ci:shell:lint`, `dprint check --incremental=false --list-different` all exited 0. No writes to the live config or main source files. Coordinator confirmed this overlay plus the before/after CI replay replaces the original absolute command.

Overlay command from the feature worktree:

```sh
main=/home/rpmessner/dev/dotfiles
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
  --ro-bind "$PWD/.gitignore" "$main/.gitignore" \
  --ro-bind "$PWD/.typos.toml" "$main/.typos.toml" --chdir "$main" -- \
  bash -ec 'typos --config .typos.toml --format brief .; task ci:shell:lint; dprint check --incremental=false --list-different; echo PASS'
```

Output (exit 0):

```
task: [ci:shell:lint] shellcheck $({ rg -l --type-add 'shell:*.{sh,bash}' --type shell '' .; rg -l -g '!*.{*}' '^#!.*bash' .; } | sort -u)
PASS
```

Review summary: Standards 0 open, Spec 0 open, Risk 1 important fixed, 0 open. Remaining: coordinator integration and owner migration.
