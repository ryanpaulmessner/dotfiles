# dot-6el.9 integration round

Merged origin/master on `refactor/dot-6el.9-file-level-links`. It advanced during the first merge, so there are two merge commits. The final HEAD includes PRs #52, #53 and #54. No push, PR, app restart, live link or install. Only the pre-existing untracked `.pi/` remains.

## Conflicts and resolutions

`435130517362d11e566e7dcce3d44a33897c7071` merged `653b7f8`:

- `AGENTS.md`: kept the file plan, real directories, owner migration and refresh-safe entry files. Removed WezTerm from the skip list, keeping master's two-platform wording.
- `Taskfile.dist.yml`: removed Ubuntu/apt checks; retained the shared file check on both platforms and the Omarchy nvim directory check.
- `taskfiles/dotfiles.yml`: preserved the cross-platform directory exclusions, removed WezTerm, kept master's other skips, nvim-only replacement and no app socket refusal. Master's root file removals merged cleanly.

`b7c72804c6eb15238ffb74db969bc70dda5a7670` merged `9e5562cee904565bfe6c3795ac55d98117b309e6`:

- `AGENTS.md`: combined #52's Go, carapace and pg_format exclusions with the file migration notes and no multiplexer management.
- `taskfiles/dotfiles.yml`: both skip-list hunks combined. All platforms skip folder links for `go ghostty tmux herdr-app herdr-core herdr`; Omarchy adds `btop carapace hammerspoon lazygit pg_format`. Only nvim is a replacement folder. No old app guard. The trimmed `tmux.conf` and both `:claude:hooks` calls are intact.

`tickets/dot-6el.md` did not conflict. `cmp` verified it was byte-identical to the requested main checkout copy in both rounds. No unresolved files. `git merge-base --is-ancestor origin/master HEAD` and `git diff --check origin/master...HEAD` exited 0.

## Final task dot:plan

```
skip herdr-core
skip herdr
link herdr-app/AGENTS.local.md <- config/herdr-app/AGENTS.local.md
link herdr-app/keys.json <- config/herdr-app/keys.json
link herdr-app/mods/copy/main.js <- config/herdr-app/mods/copy/main.js
link herdr-app/mods/copy/mod.json <- config/herdr-app/mods/copy/mod.json
link herdr-app/mods/leader/main.js <- config/herdr-app/mods/leader/main.js
link herdr-app/mods/leader/mod.json <- config/herdr-app/mods/leader/mod.json
link herdr-app/settings.json <- config/herdr-app/settings.json
link ghostty/house.conf <- config/ghostty/house.conf
copy ghostty/config <- config/ghostty/config
link tmux/dotfiles.conf <- config/tmux/tmux.conf
copy tmux/tmux.conf <- config/tmux/omarchy.conf
```

The plan covers file management. The separate folder loop has the combined skips above (taskfiles/dotfiles.yml:236–240).

## Verification

Both integrations passed `python3 scripts/test-herdr-symlink.py`: `PASS: plan, live socket round trip, old mod links, backups, state, repeat link, refresh, drift detection, Settings write-through`. This ran in an isolated worktree fixture. No full dot:symlink task or live GUI test. macOS unverified.

`docket check`: valid, no errors, five stale go marks plus `dot-6el.19: claimed, nothing running`. Both merge hooks passed. `task ci:run` passed after each resolution; final standalone tail:

```
Ran 14 tests in 5.860s

OK
....
----------------------------------------------------------------------
Ran 23 tests in 6.762s

OK
✅ All CI checks passed
```

Try it: run `task dot:plan`. Follow `docs/config-links.md` after integration with Herdr running; verify leader and a Settings change in the same window, then restore the setting. The real GUI save behavior remains an owner check.