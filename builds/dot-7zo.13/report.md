# dot-7zo.13 — scratch proof passed; owner cutover pending

Branch `feat/dot-7zo.13-herdr-config`, commit `e5cb95d3ac041e5139fc32424d76e797f4e921fc` including owner go mark. No publication, terminal changes, live writes or restarts. Leave ticket open for live acceptance.

## Standards

Reviewed against `a2b2fe65af0d4ff65c44d3083fd0247e5187fe42`. No standards findings. Directory allow-lists include their own ignore files. `docket.toml` allows exactly the required `config/herdr-app/AGENTS.local.md` (otherwise docket rejected it). Local guide points to the generated manual. Pre-commit and commit-msg gates passed normally.

## Spec

- Read the owner files before importing. `config/herdr-app/settings.json` carries zoom, sounds, ligatures, text direction, cell/line/scroll sizing, contrast and telemetry off. Replaced fixed dark appearance with `theme: omarchy` and no appearance override (installed manual lines 983–988). All other values match by JSON comparison. The generated Omarchy palette is ignored and preserved; saved layout choices can override settings. Live main layout state currently selects paper for light and omarchy for dark; verify the actual look on reopening.
- `keys.json` contains only global and terminal bindings, including Ctrl-S → leader. Tracked per owner note and t1 correction. `AGENTS.local.md` records product roles, tracked files and clone-before-edit guidance. Both existing mod links point to the main checkout's tracked `mods/{leader,copy}/{main.js,mod.json}`; the directories win over the links. Generated types and jsconfig stay ignored.
- `config/herdr/config.toml` is the older multiplexer's terminal palette, follow-cwd, prefix/shortcuts, UI, title format and disabled version checks. Parsed TOML matches live; formatter wrapped one array. The hostname placeholder is not a hostname. No secrets, IDs or key paths found in imports.
- No live `herdr-core` directory or `programs.json`. No invented defaults. Allow-listed app programs, core config.toml and templates/*.md; review before staging future files. No personal layouts/themes found. Shipped assets, generated manual/types, layout state, data, logs, locks, update files, shared/view/window state and backups are not tracked. `keys.json.before-leader` is safe for the owner to delete at cutover; nothing deleted live.
- No scratch spec findings. Declined to judge live restart, theme switching and Settings persistence: owner-only proof below.

## Risk and owner cutover

After this commit is in the **main checkout**, compare current settings/keys with the reviewed versions for intervening edits. Quit the app normally first, not the core. From an outside terminal run:

```sh
cd ~/dev/dotfiles && command -v rsync && task dot:symlink
```

This is the ordinary full symlink task: it also refreshes root files, agent links and other eligible config links. On this machine ghostty/nvim/tmux already link to main. The task copies missing Herdr state (rsync without following links or overwriting existing files), moves the originals `~/.config/herdr` and `~/.config/herdr-app` intact to their printed `.bak.YYYYMMDDHHMMSS` paths, links both to main and creates the missing core link without a backup. Keep both backup names. Existing repo files win; any conflicting live versions remain in backups. No state is staged. Do not use a temporary worktree as the destination.

A running app could write into the wrong tree, lose updates or leave a disconnected socket. The socket guard refused the scratch swap, but isn't a lock. If it fires after quit, or a copy/link fails, stop and inspect; don't bypass it. Partial copies survive and rsync won't overwrite them on retry. Never restart core for this.

Reopen, inspect `ls -ld ~/.config/herdr{,-app,-core}`, change one Settings value, check `git status --short -- config/herdr*` and `git diff -- config/herdr-app/settings.json`. Expect all three links intact and only the settings diff. Restore the setting in the UI. If proof fails stop and ask, no alternate mechanism.

Rollback with the app closed: verify each link points to the expected main checkout directory, then `unlink ~/.config/herdr-app`, `unlink ~/.config/herdr`, `unlink ~/.config/herdr-core` only for verified links. Move each exact printed app and multiplexer backup back to its original absent path (`mv ~/.config/herdr-app.bak.TIMESTAMP ~/.config/herdr-app`, likewise `herdr` with its own timestamp). Core was absent. Repo-side runtime copies remain; reconcile later changes before another swap. No additional risk findings in scratch.

## Evidence

- `python3 scripts/test-herdr-symlink.py` failed before implementation on real-directory refusal. After commit: `Herdr links, backups, state, tracked files and Settings diff OK`. Runs the real task twice in scratch, checks socket refusal, backup contents, preserved layout state, real mod directories, unchanged tracked files, empty scratch `git status --porcelain -uall` after runtime writes, then settings-only diff. The build checkout has no tracked changes; only the pre-existing untracked `.pi/jev-lens.log` remains.
- `docket check`: valid, no errors. `task ci:run`: 8 tests OK, All CI checks passed. `task dot:leaks`: 2187 commits scanned, no leaks found.
- Live snapshots below: core absent, app and multiplexer still real directories. Running app continued updating transient state.

### Before: ls -la

```text
ls: cannot access '/home/rpmessner/.config/herdr-core': No such file or directory
/home/rpmessner/.config/herdr:
total 92
drwxr-xr-x 1 rpmessner rpmessner   116 Dec  4 22:00 .
drwxr-xr-x 1 rpmessner rpmessner  1710 Dec 13 12:23 ..
-rw-r--r-- 1 rpmessner rpmessner  2983 Dec  4 21:57 config.toml
-rw-r--r-- 1 rpmessner rpmessner 85802 Dec  4 22:00 herdr-server.log
-rw-r--r-- 1 rpmessner rpmessner     0 Nov 21 11:06 .plugins.lock
-rw-r--r-- 1 rpmessner rpmessner  1221 Nov 21 16:36 release-notes.json

/home/rpmessner/.config/herdr-app:
total 968
drwxr-xr-x 1 rpmessner rpmessner    422 Dec 13 16:20 .
drwxr-xr-x 1 rpmessner rpmessner   1710 Dec 13 12:23 ..
-rw-r--r-- 1 rpmessner rpmessner  94860 Dec 12 14:15 AGENTS.md
drwxr-xr-x 1 rpmessner rpmessner    244 Dec 13 01:11 data
drwxr-xr-x 1 rpmessner rpmessner     76 Dec 12 19:13 frame
-rw-r--r-- 1 rpmessner rpmessner 797752 Dec 12 14:15 gpui-kit.d.ts
srwxr-xr-x 1 rpmessner rpmessner      0 Dec 12 19:13 herdr-app.sock
-rw-r--r-- 1 rpmessner rpmessner  31256 Dec 12 14:15 herdr.d.ts
drwxr-xr-x 1 rpmessner rpmessner   2398 Dec 12 14:15 icons
-rw-r--r-- 1 rpmessner rpmessner  15948 Dec 12 14:15 installed.json
-rw-r--r-- 1 rpmessner rpmessner   2290 Dec 12 23:16 keys.json
-rw-r--r-- 1 rpmessner rpmessner   2257 Dec 12 23:16 keys.json.before-leader
drwxr-xr-x 1 rpmessner rpmessner     96 Dec 12 14:15 layouts
drwxr-xr-x 1 rpmessner rpmessner    398 Dec 13 12:23 mods
-rw-r--r-- 1 rpmessner rpmessner    376 Dec 13 01:06 seen.json
-rw-r--r-- 1 rpmessner rpmessner    289 Dec 13 01:03 settings.json
-rw-r--r-- 1 rpmessner rpmessner   3549 Dec 13 16:19 shared.json
drwxr-xr-x 1 rpmessner rpmessner     80 Dec 13 13:43 themes
-rw-r--r-- 1 rpmessner rpmessner     45 Dec 12 19:13 update-notes.json
drwxr-xr-x 1 rpmessner rpmessner    512 Dec 12 14:15 update-notes-media
-rw-r--r-- 1 rpmessner rpmessner  14161 Dec 13 16:20 view.json
-rw-r--r-- 1 rpmessner rpmessner     91 Dec 13 11:45 window.json
```

### After: ls -la

```text
ls: cannot access '/home/rpmessner/.config/herdr-core': No such file or directory
/home/rpmessner/.config/herdr:
total 92
drwxr-xr-x 1 rpmessner rpmessner   116 Dec  4 22:00 .
drwxr-xr-x 1 rpmessner rpmessner  1710 Dec 13 12:23 ..
-rw-r--r-- 1 rpmessner rpmessner  2983 Dec  4 21:57 config.toml
-rw-r--r-- 1 rpmessner rpmessner 85802 Dec  4 22:00 herdr-server.log
-rw-r--r-- 1 rpmessner rpmessner     0 Nov 21 11:06 .plugins.lock
-rw-r--r-- 1 rpmessner rpmessner  1221 Nov 21 16:36 release-notes.json

/home/rpmessner/.config/herdr-app:
total 968
drwxr-xr-x 1 rpmessner rpmessner    422 Dec 13 16:23 .
drwxr-xr-x 1 rpmessner rpmessner   1710 Dec 13 12:23 ..
-rw-r--r-- 1 rpmessner rpmessner  94860 Dec 12 14:15 AGENTS.md
drwxr-xr-x 1 rpmessner rpmessner    244 Dec 13 01:11 data
drwxr-xr-x 1 rpmessner rpmessner     76 Dec 12 19:13 frame
-rw-r--r-- 1 rpmessner rpmessner 797752 Dec 12 14:15 gpui-kit.d.ts
srwxr-xr-x 1 rpmessner rpmessner      0 Dec 12 19:13 herdr-app.sock
-rw-r--r-- 1 rpmessner rpmessner  31256 Dec 12 14:15 herdr.d.ts
drwxr-xr-x 1 rpmessner rpmessner   2398 Dec 12 14:15 icons
-rw-r--r-- 1 rpmessner rpmessner  15948 Dec 12 14:15 installed.json
-rw-r--r-- 1 rpmessner rpmessner   2290 Dec 12 23:16 keys.json
-rw-r--r-- 1 rpmessner rpmessner   2257 Dec 12 23:16 keys.json.before-leader
drwxr-xr-x 1 rpmessner rpmessner     96 Dec 12 14:15 layouts
drwxr-xr-x 1 rpmessner rpmessner    398 Dec 13 12:23 mods
-rw-r--r-- 1 rpmessner rpmessner    376 Dec 13 01:06 seen.json
-rw-r--r-- 1 rpmessner rpmessner    289 Dec 13 01:03 settings.json
-rw-r--r-- 1 rpmessner rpmessner   3521 Dec 13 16:22 shared.json
drwxr-xr-x 1 rpmessner rpmessner     80 Dec 13 13:43 themes
-rw-r--r-- 1 rpmessner rpmessner     45 Dec 12 19:13 update-notes.json
drwxr-xr-x 1 rpmessner rpmessner    512 Dec 12 14:15 update-notes-media
-rw-r--r-- 1 rpmessner rpmessner  14208 Dec 13 16:23 view.json
-rw-r--r-- 1 rpmessner rpmessner     91 Dec 13 11:45 window.json
```
