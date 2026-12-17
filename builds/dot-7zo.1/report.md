# dot-7zo.1: How the Herdr app, herdr-core and the terminal herdr relate

Researched 2026-12-12 on this machine (Omarchy, x86_64). Read-only: no config changed, nothing installed, no server started or stopped.

Each claim is tagged **[V: how]** (verified, with the evidence) or **[I]** (inferred).

Versions seen: `herdr-app 0.1.21`, `hc 0.1.23`, `herdr 0.9.5` **[V: `--version` on each]**.

## Summary

- There are two separate products. The **app family** is `herdr-app` (GUI window) plus `herdr-core`/`hc` (the server that owns terminals). The **TUI** is the pacman package `herdr`, a tmux-like multiplexer with its own server, socket, config and CLI. They share nothing at run time.
- The "same session resumed" was the app family both times. Shell history shows `herdr-app` was typed in Ghostty, not `herdr`. The TUI's server has not run since 4 December.
- Config to track: `~/.config/herdr-app/{settings.json,keys.json,AGENTS.local.md,programs.json}` plus personal layouts, mods and themes; `~/.config/herdr-core/{config.toml,templates/}`; `~/.config/herdr/config.toml`. Everything else in those folders is rewritten by Herdr or is state.
- `herdr integration install` and `herdr --skill` only serve the TUI. The app side has no `integration` command; its equivalents are `hc --skill`, `herdr-app --skill`, hc templates and agent-emitted status escapes.

## 1. Do they share a server and session?

**No.**

| | App family | TUI |
|---|---|---|
| Binaries | `~/.local/bin/herdr-app` -> `~/.local/share/herdr-app/herdr-app`; `~/.local/bin/herdr-core` with `hc` symlink | `/usr/bin/herdr` |
| Server | `herdr-core serve` (pid 62445) plus `herdr-core hold` (pid 62904), both transient systemd user units `hc-serve-*.service`, `hc-hold-*.service` | `herdr server` (headless), not running |
| Socket | `/run/user/1000/herdr-core/default.sock` (+ `default.holder.*.sock`); app's own `~/.config/herdr-app/herdr-app.sock` | `~/.config/herdr/herdr.sock` |
| State | `~/.local/state/herdr-core/default/` (`terminals.json`, `docs.json`, `core.json`, logs, `screens/`) | `~/.config/herdr/session.json`, `session-snapshots/`, logs |
| Env in a terminal | `HC_TERMINAL_ID`, `HC_TERMINAL_SOCKET`, `HC_SCOPE` | `HERDR_ENV=1`, `HERDR_PANE_ID`, `HERDR_SOCKET_PATH`, `HERDR_BIN_PATH` |

- Table rows **[V: `ps`, `systemctl --user list-units`, `ls` of the directories, `env` in this terminal, `herdr status`, `hc server status`; TUI env names from the v0.9.5 doc `add-herdr-support.mdx`]**.
- The app's guide names two programs only, `herdr-app` and herdr-core, and says "The Herdr app is one client of it" **[V: `~/.config/herdr-app/AGENTS.md` lines 21-29]**.
- The app calls the pacman program "the TUI" and says "The app does not read the TUI's config.toml" **[V: AGENTS.md line 968; `herdr-app --skill`]**.
- `hc --skill` opens with: "It is not `herdr`, the older terminal multiplexer" **[V: `hc --skill`]**.
- Inside this app terminal `HERDR_ENV` is unset, so the TUI's CLI and skill do not apply here **[V: `env`]**.

### What actually happened

1. 14:14:55: `curl -fsSL https://releases.herdr.dev/app/install.sh | sh` **[V: `~/.zhistory` entry 151, epoch 1797102895]**.
2. 14:15:10: `herdr-app` typed in the same shell **[V: `~/.zhistory` entry 152]**. That is the GUI binary; with no arguments it opens the window **[V: `herdr-app --help`]**. `herdr-core serve` started the same second **[V: `ps` lstart]**.
3. 14:16:12: terminal `t1` was created with labels `herdr.space`/`herdr.tab` and `keep: true` **[V: `~/.local/state/herdr-core/default/terminals.json`]**.
4. The window was closed. The core and its terminal kept running: "They keep running when the window closes or updates" **[V: AGENTS.md line 25; `hc server status` uptime about 5.1 h]**.
5. 19:13:52: `herdr-app` started again, from the launcher entry whose `Exec` is `~/.local/bin/herdr-app` **[V: `ps` lstart; `~/.local/share/applications/herdr-app.desktop`]**. It reconnected to the same core and showed the same `t1`. The spaces/tabs layout lives in the core's `herdr-app` document, not in the window **[V: `docs.json`; AGENTS.md lines 100-103]**.

So nothing was "resumed": the same live terminal was shown by a second window process.

The TUI was not involved. Its only log, `~/.config/herdr/herdr-server.log`, ends 2026-12-05 03:00 UTC with a host-shutdown exit, there is no `session.json`, and `herdr status` reports "server: not running" **[V: log tail, `ls`, `herdr status`]**. That no other launch happened today is **[I]**: the history file holds only what zsh has flushed.

### Is there a TUI client for herdr-core?

- Bare `hc` is "pick a terminal and attach (new... on top)" and `hc attach [t]` puts the current terminal on one core terminal, `ctrl+\` detaches **[V: `hc --help`, `hc attach --help`]**. It is a single-terminal attach, not a multiplexer UI: "It does not arrange windows; use `herdr-app --skill` for that" **[V: `hc --skill`]**.
- An unofficial AUR package `hc-tui-bin` ("Terminal UI for herdr-core (hc)") exists **[V: AUR RPC search]**. Not evaluated.
- A terminal started with `hc run --keep --label herdr.space=<id> --label herdr.tab=<id>` shows up in the app **[V: AGENTS.md lines 146-149]**.

## 2. Track / ignore lists

### `~/.config/herdr-app` (or `$HERDR_APP_HOME`)

Source for ownership: the file table in AGENTS.md lines 78-96 and lines 222-256, 712-716, 1143-1147 **[V]**, plus the directory listing **[V]**.

**Track (user-owned):**

| Path | Notes |
|---|---|
| `settings.json` | "The person". Herdr also writes it when Settings or layout options change. |
| `keys.json` | Any edit, even whitespace, makes the whole file yours; new default shortcuts must then be added by hand. |
| `AGENTS.local.md` | "Herdr never writes or replaces it". Does not exist yet. |
| `programs.json` | Does not exist yet. |
| `layouts/<your-name>.json` and its preview image | Clones made with `layout.clone` are yours and never updated. |
| `mods/<your-name>/` | Except the generated files below. |
| `themes/<your-name>.json`, `fonts/`, your own icon or background folders | |

**Ignore (rewritten on start, or state):**

| Path | Why |
|---|---|
| `AGENTS.md`, `herdr.d.ts`, `gpui-kit.d.ts` | Rewritten on every start |
| `frame/`, `icons/` | Rewritten by Herdr |
| Shipped layouts `layouts/{main,terminals,win98}.json`, `layouts/win98.svg` | "replaced whole on every start" |
| Shipped mods (24 folders, names listed in `seen.json`) | Same; an edited one is moved to `<name>-edited` |
| `themes/atom-one-dark.json`, `themes/win98.json` | Shipped |
| `mods/*/jsconfig.json`, `mods/*/gpui-kit.d.ts` | Written by the app into mod folders |
| `layouts/.state/` | Saved clicks; "Don't edit those files" |
| `view.json`, `window.json`, `windows.json`, `shared.json`, `seen.json`, `installed.json`, `data/` | Written by Herdr: focus, window position, mod state, bookkeeping |
| `update-notes.json`, `update-notes-cache.md`, `update-notes-media/` | Update bookkeeping and cache |
| `telemetry/` | Holds an install `id` and a send queue |
| `herdr-app.sock` | Socket |
| `*.error`, `*.reset-*`, `*.old-*`, `*.corrupt-*`, `*-edited` | Error reports and set-aside copies |

Sizes: `mods` 7.5 MB, `gpui-kit.d.ts` 780 KB, `update-notes-media` 772 KB **[V: `du`]**.

Recommendation **[I]**: with a directory symlink, use an allow-list `.gitignore` (ignore everything, then un-ignore the Track rows). Per-file symlinks are risky: Herdr saves state atomically and renames `keys.json` aside on the escape hatch, either of which can replace a symlink with a plain file.

`settings.json` currently holds only defaults and no personal data **[V: file read]**. `shared.json` and `view.json` hold space ids and the chosen layout; `terminals.json` (outside this folder) holds working directories and agent titles **[V]**.

### `~/.config/herdr-core` (does not exist yet)

- Track: `config.toml` and `templates/<name>.md` **[V: `hc --help`, `hc templates --help`, `hc --skill`]**.
- Config keys present in the binary: `notes`, `notes_quiet`, `draft_wait`, `wait_timeout`, `shell`, `restore_screen`, `detach_key`, `history_mb`, `socket`, `machine_timeout` **[V: `strings` on `herdr-core`]**. Only the first six are documented in `hc --help` or `hc --skill`.
- State lives elsewhere: `~/.local/state/herdr-core/` and `/run/user/1000/herdr-core/` **[V: `ls`]**. That hc writes nothing into the config folder is **[I]**; where `hc machine add` stores machines was not determined.

### `~/.config/herdr` (TUI)

- Track: `config.toml` **[V: `herdr --help`, agent-guide.md]**. It is a plain file today, not a symlink, and its header says it mirrors the Omarchy tmux config **[V: `readlink`, file read]**.
- Ignore: `herdr.sock`, `*-client.sock`, `herdr.log`, `herdr-client.log`, `herdr-server.log` (86 KB now), `session.json`, `session-snapshots/`, `sessions/<name>/`, `release-notes.json`, `.plugins.lock` **[V: `ls`, `herdr --help`, `strings` on `/usr/bin/herdr`, `session-state.mdx`, agent-guide.md]**. `herdr config reset-keys` also leaves a backup of `config.toml` there **[V: `herdr --help`]**.

## 3. Install and update

| | Installed here | Update path |
|---|---|---|
| `herdr` (TUI) | pacman, repo `omarchy`, 0.9.5-1 **[V: `pacman -Qi`, `pacman -Si`]** | pacman. `herdr update` is only for installs made by Herdr's own installer **[V: `install.mdx`]**. `[update] version_check = false` is already set **[V: config.toml]**. |
| `herdr-app` | `releases.herdr.dev/app/install.sh` into `~/.local/share/herdr-app`, symlink in `~/.local/bin`, `.desktop` file and icon under `~/.local/share` **[V: script text, `~/.zhistory`, `ls`]** | Self-updating. `"updates": "auto"` is the default: checks hourly, stages, installs on quit or restart. `"notify"` and `"off"` exist; `HERDR_APP_NO_UPDATE` disables it. Re-running the script also updates **[V: AGENTS.md lines 989-996; script header]**. |
| `herdr-core` / `hc` | The app script ran `releases.herdr.dev/core/install.sh` because no core existed; binary in `~/.local/bin/herdr-core`, `hc` symlink beside it **[V: both scripts; `ls`]** | `hc update` (terminals keep running), or the app: first launch after an app update updates the core within the same generation, and `app.update_core` does it on demand **[V: `hc update --help`; AGENTS.md lines 892, 989-992]**. A package-managed core is left to its package manager **[V: `hc --skill`, AGENTS.md line 999]**. |

Packages also exist: `omarchy/herdr-app 0.1.20-1` and `omarchy/herdr-core 0.1.23-1` in the Omarchy repo, and `herdr-app`, `herdr-app-bin`, `herdr-core`, `herdr-core-bin` on AUR **[V: `pacman -Ss herdr`, AUR RPC]**. The Omarchy app package is one version behind the script install (0.1.20 vs 0.1.21) **[V]**. How the in-app updater behaves under a pacman-installed app was not tested.

## 4. What reaches agent context

### TUI side

- `herdr integration install claude` writes `~/.claude/hooks/herdr-agent-state.sh` and adds hook entries to `~/.claude/settings.json`. The hook reports the Claude session id to the TUI socket on `SessionStart` so the TUI can resume the session after a server restart. It adds no prompt text; Claude's state still comes from screen detection **[V: `integrations.mdx` v0.9.5]**.
- `install pi` writes `~/.pi/agent/extensions/herdr-agent-state.ts`; this one also reports state **[V: same]**.
- `install codex` writes `~/.codex/herdr-agent-state.sh`, edits `hooks.json` and sets `[features] hooks = true` in `~/.codex/config.toml` **[V: same]**.
- `herdr integration status` here: every agent "not installed" except `antigravity-cli: current (v4)` at `~/.gemini/config/hooks/herdr-agent-state.sh` **[V: command output, `ls`]**.
- `herdr --skill` prints a 214-line `SKILL.md` (name `herdr`) teaching an agent to drive panes with the `herdr` CLI. Its first rule is to stop unless `HERDR_ENV=1`. It is installed by hand or with `npx skills add herdrdev/herdr --skill herdr -g`; nothing installs it automatically **[V: `herdr --skill`, `agent-skill.mdx`]**.

These hooks talk to the TUI socket only, so installing them does nothing for the app **[I]**.

### App / hc side

- There is no `integration` subcommand in `hc` or `herdr-app` **[V: `hc --help`, `herdr-app --help`]**.
- Status comes from the program itself through OSC 7501 escapes, and resume commands through OSC 7577 **[V: `hc --skill`; AGENTS.md line 160]**. Claude Code in `t1` already shows as `claude-code` / `working` with no Herdr hook in `~/.claude/settings.json` **[V: `hc ls`, `terminals.json`, `grep -c herdr` = 0]**. That Claude Code emits the escapes natively is **[I]**.
- `hc --skill` (379 lines) and `herdr-app --skill` (264 lines) print manuals. Nothing loads them automatically; `hc --help` ends "Agent? Run: hc --skill" **[V]**. AGENTS.md line 1501 mentions "a small herdr-core skill you can install with the user's permission"; the piped `hc --skill` output contains no install step, so that was not confirmed.
- **Templates**: Markdown files in `~/.config/herdr-core/templates/<name>.md` with frontmatter `name`, `description`, `command` (including model) and a body of instructions. `hc run <template> "<task>"` combines body and task into the agent's first message **[V: `hc --skill`]**. `hc templates` returns `{"templates":[]}` here **[V]**.
- **`notes`**: by default hc types into agents. A parent gets notes about its children (exit, blocked, error), and messages sent with `hc send` arrive wrapped as `<hc from="t7 review">...</hc>`, sometimes with a `reach=` hint. `notes = false` stops both: "hc types nothing on its own (no notes to parent agents, no <hc> tags on messages)" **[V: `hc --help`, `hc --skill`]**. `notes_quiet` and `draft_wait` control timing **[V]**.
- **`AGENTS.local.md`**: read only when an agent opens `~/.config/herdr-app/AGENTS.md`, which tells it to read the local file too. `herdr-app --skill` sends agents to AGENTS.md when customizing layouts, keys or mods. Neither file is injected into any agent's context by Herdr **[V for the instructions; I for "not injected"]**.
- Environment: every hc terminal gets `HC_TERMINAL_ID`, `HC_TERMINAL_SOCKET`, `HC_SCOPE`, and `TERM_PROGRAM=ghostty` **[V: `env`; `hc --skill`]**.

## Surprises

- **User lingering was enabled today.** `/var/lib/systemd/linger/rpmessner` was created at 14:15, the minute the core first started, and `loginctl` reports `Linger=yes` **[V: `ls`, `loginctl show-user`]**. `hc --skill` says "On Linux with systemd, hc tries to enable lingering" **[V]**; that hc was the cause is **[I]**. User services now survive logout.
- **Telemetry is on by default** in the app: a daily anonymous count report, with an id in `telemetry/id`. `"telemetry": false` in `settings.json`, `DO_NOT_TRACK=1` or `HERDR_TELEMETRY=0` turns it off **[V: AGENTS.md lines 1064-1071]**.
- **The install scripts tag downloads** with `?src=install|reinstall|update` for a download counter **[V: script text]**.
- **hc terminals claim to be Ghostty** (`TERM_PROGRAM=ghostty`, identity `ghostty 1.3.2-dev`), which makes it easy to mistake an app terminal for a Ghostty window **[V: `env`, `terminals.json`]**.
- **An `antigravity-cli` TUI integration is installed** from 4 December, while Claude, Pi and Codex are not **[V]**.
- **`omarchy-herdr`** (0.8.0, "with Omarchy pane border support") is a separate package that conflicts with `herdr` **[V: `pacman -Ss`, `pacman -Qi`]**.

## Not verified

- Whether hc writes anything into `~/.config/herdr-core`, and where machine definitions are stored.
- Whether a directory symlink for `~/.config/herdr-app` survives the app's start-time rewrites (not tested; read-only ticket).
- Behaviour of the in-app updater with pacman-installed `herdr-app` / `herdr-core`.
- The TUI's exact Claude hook contents (not installed here; described from docs).

## Sources

- `~/.config/herdr-app/AGENTS.md` (all 1516 lines), `herdr.d.ts` (not needed beyond AGENTS.md's summary)
- `hc --help`, `hc --skill`, `hc {attach,server,update,templates,run,machine,connect,keep} --help`, `hc server status`, `hc ls`, `hc templates`
- `herdr-app --help`, `herdr-app --skill`
- `herdr --help`, `herdr --skill`, `herdr status`, `herdr integration status`, `herdr {update,session,server,channel} --help`, `~/.config/herdr/release-notes.json`, `herdr-server.log`
- https://releases.herdr.dev/app/install.sh, https://releases.herdr.dev/core/install.sh, https://releases.herdr.dev/app/latest.json
- https://herdr.dev/llms.txt, https://herdr.dev/agent-guide.md
- https://github.com/herdrdev/herdr README and, at tag v0.9.5, `docs/next/website/src/content/docs/{integrations,agent-skill,add-herdr-support,install,session-state}.mdx`
- `pacman -Qi/-Si/-Ss/-Ql herdr`, AUR RPC search `herdr`
- Local state: `ps`, `systemctl --user`, `loginctl`, `~/.zhistory`, `~/.local/state/herdr-core/default/`
