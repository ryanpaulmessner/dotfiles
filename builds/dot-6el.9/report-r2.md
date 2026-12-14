# dot-6el.9 revision 2 — keep Herdr open

Supersedes report.md. The owner's clarification overrides the ticket's macOS exception and the original app-closure requirement. No live changes, no deployment, no push. Only the pre-existing untracked `.pi/` remains.

## Standards

Reviewed against `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`. All commit hooks passed. The two follow-up commits separate multiplexer removal from app migration. AGENTS.md and docs/config-links.md now keep Herdr open. The folder loop excludes all Herdr names on both platforms; preserve those exclusions when integrating .8.

- `a142ae955cdeb7877063c5655f5e497e2be6f368` supplied tickets
- `bf97a79e78de75cbe7cd0b06376387f8de4fb57f` helper, task plan, doctor, ignores, tests
- `97b631cef1b81b9dc3f092f7f2f8a77983b35d32` initial docs
- `db4defa06e9f5187ea37505471dc89dfda95f716` delete config/herdr/config.toml and its ignore for both platforms
- `515bb0c7e3f394ebd3ad573ce4b75516e543ae55` atomic app migration, open-socket regression test, updated guide

## Spec

`git ls-files config/herdr/` is empty. Stock multiplexer config stays local. No core scaffolding or core links. Seven app files (settings, keys, local notes and four personal mod files) link into real directories. No rsync into Git or app/mod, core, mux, tmux plugin or Ghostty local state ignores. Review untracked state before staging anything in the main checkout.

`task dot:plan` printed `skip herdr-core`, `skip herdr`, the seven app links, `link ghostty/house.conf`, `copy ghostty/config`, `link tmux/dotfiles.conf <- config/tmux/tmux.conf`, `copy tmux/tmux.conf <- config/tmux/omarchy.conf`. Stock refresh follows file symlinks via cp -f; the two refreshable entry files therefore remain regular copies loading linked house configs. Doctor detects replaced entries. On macOS Ghostty and tmux files link directly.

This replaces dot-7zo.13's three directory swaps and state handling. Keep its app settings (telemetry off, Omarchy theme), customized keys, mods, local notes, documentation and secret checks. Owner verification of actual Settings UI write-through remains outstanding. Staged gitleaks passed; no history scan.

## Risk and checks

On Omarchy the helper uses GNU mv --exchange --no-copy -T for existing app files and the two legacy mod symlinks pointing into this checkout. It stages complete mod directories before exchange. Previous entries land in a private sibling backup outside the watched app folder. No app or socket swap, no gap, no copy fallback. Other directory links are refused. Exchanges are atomic per entry, not one transaction for the entire plan. If exchange fails, retain the backup and stop. macOS uses same-filesystem rename for files; Omarchy-only legacy mod conversion isn't attempted there.

- New open-socket test failed on the old helper, passed on HEAD. `python3 scripts/test-herdr-symlink.py`: `PASS: plan, live socket round trip, old mod links, backups, state, repeat link, refresh, drift detection, Settings write-through`. Concurrent reads of settings, keys and both mods during migration; same app and socket inodes; successful connection and byte transfer afterward. Ran installed refresh-herdr-app and refresh-config in isolated HOME; no Git changes from refresh or generated state. Simulated settings write changed only settings.json.
- Executed revised guide block in scratch HOME: `PASS guide: live socket, mods unchanged, Ghostty local file, stale mux link`. The helper, not the guide block, exchanges the mod links.
- `git diff --check 7fa905d...HEAD` and shellcheck clean. `docket check` valid, errors [], five pre-existing stale go warnings. `task ci:run` exit 0, tail:

```
Ran 10 tests in 3.655s

OK
...........
----------------------------------------------------------------------
Ran 23 tests in 6.737s

OK
✅ All CI checks passed
```

Not verified: macOS, live app behavior or real GUI saves, running Ghostty/tmux sessions, live doctor, or the prohibited full link task. The proof used a listening Unix socket and real filesystem exchanges, not the owner's app. No scratch windows opened.

## Try it (owner)

Keep the existing Herdr window open. Run `task dot:plan`. After integration use `docs/config-links.md` from the main checkout: review state, run its backup block, then `bash scripts/config-files.sh link` and `task doctor`. Try the leader key in that same window, change a setting, run `bash scripts/config-files.sh check` and `git status --short -- config`. Only settings.json should change. Restore the setting. If the app detaches the link, preserve the changed file and report it before relinking. Check Ghostty splits and the tmux prefix in new sessions.