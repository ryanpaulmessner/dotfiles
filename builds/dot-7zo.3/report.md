# dot-7zo.3: where agent context reaches the foreman service

Researched 2026-12-12, read-only. Sources are the files named in each row and the CLI source in
`~/dev/utils/foreman/lib/foreman/`. No secret values are reproduced; only variable names and file paths.

## Answer

Agents reach for the service from one place that matters: the `foreman` skill
(`~/dev/utils/skills/skills/foreman/SKILL.md` lines 91-260) and the skills that send agents into those
sections (`dispatch`, `orient`, `flow`, `to-tickets`, `tight-spec`, `design-pack`, plus one-line
`foreman ask decision` rules in `tdd`, `diagnosing-bugs`, `verify-before-claiming`, `lessons`). Two pieces of
machinery do it without being told: the pi extension `pi/foreman-wait` and the `pi-window` launcher.

Every `<!-- BEGIN FOREMAN -->` block and `~/dev/AGENTS.md` are already offline-only. No Claude Code, Codex,
antigravity or opencode config mentions foreman. The shell exports one variable, `FOREMAN_TOKEN_FILE`, and
defines one function, `coord`, that starts the three stopped units.

## Current state (observed)

| Fact | Evidence |
| --- | --- |
| `foreman-web`, `foreman-worker`, `foreman-tmux` are inactive and disabled | `systemctl --user is-active` / `is-enabled` |
| No `tmux -L foreman` server | `tmux -L foreman ls`: "no server running" |
| **System `postgresql.service` is still active and enabled** | `systemctl status postgresql`: running since 12:27 today. This differs from the ticket's premise that Postgres was stopped. |
| Databases `foreman`, `foreman_test_*`, `foreman_acceptance_*` exist; `foreman_dev` does not | `psql -l` filter. `foreman_dev` is the CLI's default spool target (`cli_transport.ex:139-154`), so the agent CLI's Postgres fallback fails today unless `FOREMAN_DATABASE_URL`/`DATABASE_URL` is set in the agent's shell. Neither is set. |
| Agent shell env has exactly one foreman variable: `FOREMAN_TOKEN_FILE` | `env` in this session |

## The CLI: which verbs touch the service

Routing is in `lib/foreman/cli.ex:97-120`; offline verbs are listed in `lib/foreman/ticket_cli.ex:4,37-46`;
HTTP and the Postgres spool are in `lib/foreman/cli_transport.ex`.

| Verbs | Class | Needs |
| --- | --- | --- |
| `new`, `show`, `ls`, `ready`, `update`, `close`, `reopen`, `dep add/rm`, `note <id> "<text>"`, `tree`, `renumber`, `check` | OFFLINE | `tickets/` in the checkout. Writes and `check`'s doc rules also read `~/.config/foreman/foreman.toml` (`ticket_cli.ex:395`, `doc_check.ex:67`). |
| `doc path ...` | OFFLINE | `foreman.toml` repo registry (`doc_cli.ex:73`). |
| `adopt` | OFFLINE | Writes `foreman.toml`, `tickets/`, AGENTS.md block, `.foreman/hooks`. |
| `child-environment` | OFFLINE | Prints env only. |
| `show`/`ls` with `--overlay`, `--stage`, `--project` or `--repo`; `show`/`ls` in a directory without `tickets/` | SERVICE | HTTP. Reads are never spooled. |
| `dispatch`, `progress`, `report`, `review`, `changes`, `commit`, `abandon`, `revive` | SERVICE | HTTP, then Postgres spool. |
| `epic create/spec/approve/ticket/abandon/revive` | SERVICE | Same. |
| `ask <kind>`, `ask update`, `wait`, `withdraw`, `card-reply`, `answer` | SERVICE | Same. `wait` polls until its timeout (skills use 7200 s). |
| `attach`, `detach` | SERVICE | Same. |
| `note --all-coordinators`, `session register`, `session capture`, `session-hook`, `coordinator` | SERVICE | HTTP; `coordinator` also needs `tmux -L foreman`. |

Service calls POST to `$FOREMAN_URL/api/commands` (default `http://127.0.0.1:4747`) with a bearer token read
from the file named by `FOREMAN_TOKEN_FILE` (`agent_token.ex`). With no token file the CLI skips HTTP and goes
straight to the spool attempt.

Measured with services down, in `~/dev/dotfiles`:

| Command | Result |
| --- | --- |
| `foreman ready --json` | Ticket JSON, 0.3 s |
| `foreman check` | `tickets valid`, exit 0 |
| `foreman tree dot-7zo --json` | Ticket JSON |
| `foreman doc path report dot-7zo.3 --next` | This file's path, exit 0 |
| `foreman show dot-7zo.3 --overlay --json` | `{"warning":"foreman unavailable; read was not queued"}`, **exit 0**, 0.3 s |
| `foreman ls --stage building --json` | Same warning, **exit 0** |

Service verbs fail fast and exit 0 with a warning, so nothing breaks. The cost is that agents keep issuing
them, read the warning, and (per the skill) treat asks as "unresolved, not permission" and wait or stall.
Write verbs were not run.

## Inventory

### AGENTS.md and FOREMAN blocks

| Path | Tells agents to | Class | Action |
| --- | --- | --- | --- |
| `~/dev/AGENTS.md:31` (`CLAUDE.md`, `GEMINI.md`, `.cursorrules` are symlinks) | Use ticket files; lists `ready/show/new/update/note/close/dep/check`, "work offline" | OFFLINE | Keep |
| `~/dev/AGENTS.md:38` ("Build sessions go to pi windows via `dispatch`") | Routes to the `dispatch` skill | MIXED (indirect) | Keep if dispatch is gated; otherwise strip the sentence |
| `<!-- BEGIN FOREMAN -->` block, identical (5 lines, same hash) in 16 files: `dotfiles`, `games/wow-addons`, `.../ui-o-matic`, `.../we_go_next_dev`, `music/form-engine`, `music/fe-{audio,hands,omarchy,sound}`, `utils/foreman`, `utils/fm-{flakes,nobeads,requests,worksync}`, `utils/skills`, `utils/sk-worksync` | "Use the globally linked `foreman` skill" | OFFLINE pointer; inherits whatever the skill says | Keep. Nine of the 16 are worktrees and need no edit. |
| `utils/foreman/AGENTS.md:10-11` (and its `fm-*` worktrees) | Describes board state and `deploy/board-update` | SERVICE, but it is the app's own repo | Keep |
| `<repo>/.foreman/hooks/pre-commit` (15 checkouts; `core.hooksPath=.foreman/hooks` in six main repos) | Runs `foreman check` on commit | OFFLINE | Keep |
| `~/dev/dotfiles/lefthook.yml:15-16` | Runs `foreman check` on commit | OFFLINE | Keep |
| `~/.agents/AGENTS.md` (linked to `~/.gemini/config/AGENTS.md`) | Comment only | none | Keep |

### Skills (`~/dev/utils/skills/skills`, linked into `~/.claude/skills` and `~/.agents/skills`)

| Path | Tells agents to | Class | Action |
| --- | --- | --- | --- |
| `foreman/SKILL.md:1-89` | Ticket CLI table, document layout, `doc path` | OFFLINE | Keep |
| `foreman/SKILL.md:3` (description) | Triggers on "build sessions, approvals, close-out" | MIXED | Strip to tickets, documents, adopt |
| `foreman/SKILL.md:10-12` | "the board owns session, progress, review and draft-epic facts" | SERVICE | Strip |
| `foreman/SKILL.md:91-141` | Board events through `foreman-send`; `FOREMAN_URL`, `FOREMAN_TOKEN_FILE`, `FOREMAN_ACTOR/SESSION/PARENT`; ticket stage verbs | SERVICE | Gate or remove |
| `foreman/SKILL.md:143-236` | `ask`/`wait` approvals, push/open_pr/merge through the board, card writing, `note --all-coordinators`, `card-reply`, `answer` | SERVICE | Gate or remove. This is the section that makes agents wait up to 7200 s on a dead service. |
| `foreman/SKILL.md:238-260` | `epic` draft verbs, `attach/detach`, `show --overlay`, `ls --stage` | SERVICE | Gate or remove |
| `foreman/scripts/foreman-send` | 5 s bounded wrapper, always exit 0 | SERVICE helper (harmless) | Remove with the section |
| `foreman/templates/session-launch/*.md` (5) | "Follow the foreman skill for board updates" | SERVICE (used only by the board's launcher) | Leave; unused while the service is off |
| `dispatch/SKILL.md:14,23,35,140-141` | Ticket detection, `doc path`, `update --status`, `ready --json` | OFFLINE | Keep |
| `dispatch/SKILL.md:12` | Scripts inherit `$TMUX`, "including `-L foreman`" | SERVICE mention | Strip the clause |
| `dispatch/SKILL.md:15-17,53-54,62,66-68,72-73,90,108-125,129` | `progress`/`report`/`review`/`changes`/`commit` events; `ask decision`, `ask review_ui`, `ask push`, `ask open_pr`, `ask session_waiting`, `wait`; "never substitute `git push`... for the board" | SERVICE | Gate. Close-out step 6 has no path without the board, so push/PR needs a replacement rule (user does it, or report the commands). |
| `dispatch/scripts/pi-window:94-98,138-151` | Exports `FOREMAN_ACTOR/SESSION/PARENT/TICKETS`; runs `foreman session register` and `foreman dispatch` (bounded, best-effort) | MIXED: tmux launch is generic, two calls are SERVICE | Gate the two calls; keep `doc path` at line 78 |
| `dispatch/scripts/preview-cleanup.py:47` | `foreman show <id> --overlay --json` | MIXED (line 47 SERVICE; 38, 42 OFFLINE) | Gate line 47; check how it treats the warning |
| `dispatch/scripts/ready-repos.py`, `pi-wait`, `pi-pane`, `scratch-pane-check.py` | `foreman ready`, pane polling, reads `FOREMAN_SESSION` as a name | OFFLINE | Keep |
| `orient/SKILL.md:16-29` | `systemctl --user show foreman-*`, `curl $FOREMAN_URL/needs-you`, `foreman ls --overlay --json` | SERVICE | Remove step 1 or gate it |
| `orient/SKILL.md:31-40` | Overlay stages, `tmux -L foreman list-windows`, match board sessions | SERVICE | Gate; keep the plain `tmux list-windows` line |
| `orient/SKILL.md:48,62,64-66` | `ready-repos.py`, local `show`, the "If foreman is unavailable" fallback | OFFLINE | Keep; make the fallback the default path |
| `flow/SKILL.md:12-19` | Post a `foreman ask chore` card when a user-invoked skill is due; "a note only in chat never reaches the user" | SERVICE | Strip; say it in chat |
| `flow/SKILL.md:57-60` | "best-effort board events"; questions via `ask decision`/`wait`; close-out via board | SERVICE (57 is MIXED) | Strip board clauses; keep ticket detection |
| `to-tickets/SKILL.md:20-34` | Start gate is a **Break into tickets** board card; `ask decision` + `wait` | SERVICE | Gate; allow chat approval |
| `to-tickets/SKILL.md:39-49,131-134,166` and `references/files.md` | `new`, `check`, `tree`, `ready`, `doc path` | OFFLINE (line 49 has one `ask decision`) | Keep; strip line 49 |
| `to-tickets/SKILL.md:112-117,142-164` | Rundown on a card; "Link the board draft (required)" with `epic ticket`/`epic approve` | SERVICE | Remove or gate; "required" blocks completion today |
| `tight-spec/SKILL.md:41,45,141,146` | Create draft epic, send `epic spec`, `epic approve` | SERVICE | Strip lines |
| `design-pack/SKILL.md:12,23,90-92` | Path from Documents section (offline); `ask decision`; `epic approve --design` | MIXED | Strip 23 and 90-92 |
| `finishing-a-development-branch/SKILL.md:49-50` | Read `merge_policy` from `foreman.toml` | OFFLINE (config file) | Keep |
| `finishing-a-development-branch/SKILL.md:152` | "close-out goes through the board instead" | SERVICE | Strip |
| `lessons/SKILL.md:10,39` | `foreman answer`; approval on a `foreman ask decision` card | SERVICE | Strip two clauses |
| `lessons/SKILL.md:14,22,37` | `show`, `check`, `new --labels lesson` | OFFLINE | Keep |
| `tdd/SKILL.md:24,65`, `diagnosing-bugs/SKILL.md:11`, `verify-before-claiming/SKILL.md:15` | "ask the user on a `foreman ask decision` card" | SERVICE | Strip; ask in chat |
| `devserve/SKILL.md:21`, `scripts/devserve:424` | Owner name from `FOREMAN_SESSION` env | OFFLINE (a name only) | Keep |
| `wayfinder`, `implement`, `triage`, `handoff`, `research`, `pr`, `code-review`, `skills-sync`, `principles/references/encode-lessons-in-structure.md` | Ticket verbs and `doc path` only | OFFLINE | Keep |
| `~/dev/utils/skills/scripts/sync.py:126,132` | `foreman ls --json`, `foreman new` | OFFLINE | Keep |
| `~/dev/utils/skills/catalog.toml:55-56` | Manifest entry for the skill | none | Keep |
| `~/dev/utils/skills/agents/reviewer.md`, `bin/` (empty) | No foreman reference | none | Keep |
| `~/dev/utils/skills/pi/foreman-wait/` | pi extension: on every prompt, question or usage limit runs `foreman ask session_waiting` / `foreman session-hook` (5 s cap). Inactive unless `FOREMAN_TICKETS`, `FOREMAN_SESSION` and `FOREMAN_ACTOR` are set, which `pi-window` does. | SERVICE | Remove from pi `packages` |
| `~/dev/utils/skills/pi/house-guard/` | Runs Claude hooks; no foreman reference | none | Keep |

### Harness config

| Path | Finding | Class | Action |
| --- | --- | --- | --- |
| `~/.pi/agent/settings.json` `packages` | Loads `../../dev/utils/skills/pi/foreman-wait` | SERVICE | Remove that one entry |
| `~/.pi/agent/extensions`, `~/.pi/agent/skills` | Omarchy and superwhisper links only | none | Keep |
| `~/.claude/settings.json`, `settings.local.json`, `~/.claude/hooks/*.sh` | No hooks key, no env, no foreman reference; no `~/.claude/CLAUDE.md` | none | Keep |
| `~/.claude/skills`, `~/.agents/skills` | Symlinks to the house skills (rows above) | via skills | Fix at the source |
| `~/.codex/config.toml`, `rules/`, `prompts/`, `memories/` | No foreman reference. `~/.codex/skills` holds stale links into `utils/skills/skills/engineering|productivity/...`, which no longer exist. | none | Keep (the dangling links are a separate cleanup) |
| `~/.gemini/settings.json`, `~/.gemini/config/{hooks.json,config.json,skills}`, `~/.gemini/antigravity-cli/settings.json` | No foreman reference; no house skills linked. agv sees foreman only through repo `AGENTS.md`/`GEMINI.md`. | none | Keep |
| `~/.config/opencode/{cli.json,opencode.json}` | No foreman reference | none | Keep |

### Shell and config

| Path | Finding | Class | Action |
| --- | --- | --- | --- |
| `~/.zshenv.local:2` | `export FOREMAN_TOKEN_FILE=...`; the only `FOREMAN_*` variable in agent shells | SERVICE credential | Remove the line: the CLI then fails closed even if the units are started again |
| `~/dev/dotfiles/aliases:235-244` (`coord`) | Starts any stopped `foreman-tmux/web/worker` unit, then `airmux start -t "tmux -L foreman"` | SERVICE | Remove, or drop the `systemctl start` loop. It is a human command, but it undoes the disable. |
| `~/dev/dotfiles/config/airmux/coordinator.yml` | Pane command `foreman coordinator` | SERVICE | Remove with `coord` |
| `~/dev/dotfiles/zshrc`, `zshenv`, `config/zsh/*`, `~/.zshrc.local`, `~/.aliases.local`, `~/.bashrc` | No foreman reference | none | Keep |
| `~/dev/dotfiles/taskfiles/dotfiles.yml:255` | Comment about `core.hooksPath` | none | Keep |
| `~/.config/foreman/foreman.toml` | Repo registry (prefix, path, `merge_policy`) | OFFLINE: required by `doc path`, ticket writes and `check` | Keep |
| `~/.config/foreman/runtime.env`, `web.env` | Service unit env (names: `DATABASE_URL`, `PATH`, `PORT`, `POOL_SIZE`, `FOREMAN_TOKEN_FILE`, `FOREMAN_EXTERNAL_TMUX_SOCKET`, `SECRET_KEY_BASE`) | SERVICE; not read by agent shells | Keep |
| `~/.config/systemd/user/foreman-{web,worker,tmux}.service` | Disabled, inactive | SERVICE | Keep as is |
| `~/.local/bin/foreman` (escript), `~/.local/lib/foreman` (release) | The escript is the offline CLI; the release is the service | escript OFFLINE+SERVICE verbs; release SERVICE | Keep the escript |

Variables the CLI reads (names only): `FOREMAN_URL`, `FOREMAN_TOKEN_FILE`, `FOREMAN_ACTOR`,
`FOREMAN_SESSION`, `FOREMAN_PARENT`, `FOREMAN_TICKETS`, `FOREMAN_CONFIG_DIR`, `FOREMAN_DATABASE_URL`,
`DATABASE_URL`, `PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE`, `TMUX`, `TMUX_PANE`.

## Minimum edits

In order of effect per line changed:

1. **`skills/foreman/SKILL.md`**: cut lines 91-260 and the board sentence at 10-12; rewrite the description
   to tickets, documents and adopt. Every repo block and most skills point here, so this removes the
   instructions for all four harnesses at once. If the service may come back, move the cut text to
   `skills/foreman/references/board.md` behind one line: "The board service is off; do not run these."
2. **Replace the approval channel in one sentence** in the same skill: "Questions and approvals go to the
   user in chat; pushes and PRs are the user's." Without it, the `foreman ask decision` lines in `dispatch`,
   `flow`, `to-tickets`, `tdd`, `diagnosing-bugs`, `verify-before-claiming`, `lessons` and `design-pack`
   still send agents to a dead command.
3. **`dispatch`, `flow`, `to-tickets`, `orient`**: strip the lines listed above. These four carry their own
   service commands and do not depend on the foreman skill's text. `to-tickets` "Link the board draft
   (required)" and `dispatch` close-out step 6 are the two that block completion.
4. **`~/.pi/agent/settings.json`**: remove the `foreman-wait` package entry.
5. **`dispatch/scripts/pi-window`**: drop the `session register` and `dispatch` calls (lines 94-98, 138-151).
6. **`~/.zshenv.local`**: remove the `FOREMAN_TOKEN_FILE` export.
7. **`~/dev/dotfiles/aliases`**: remove `coord` and `config/airmux/coordinator.yml`.

Steps 1-3 change what agents are told. Steps 4-5 stop automatic calls. Steps 6-7 stop the service being
reachable or restarted by accident. No AGENTS.md needs editing.

A code-level alternative to editing eight skills: make the CLI refuse service verbs when a config flag says
the board is off, with a one-line message. That needs a foreman release and still leaves the instructions
in context, so it complements steps 1-3 and does not replace them.

## Not verified

- Write verbs (`progress`, `ask`, `commit`...) were not run, so the spool-failure path is read from source,
  not observed.
- Whether Codex loads `~/.agents/skills` on this install was not tested; `~/.codex/config.toml` has no
  skills setting.
- Draft, session and ticket files under `~/dev/utils/skills/{drafts,docs,tickets}` mention foreman but are
  not loaded into agent context; they were not classified line by line.
- `preview-cleanup.py`'s behaviour on an overlay warning was not traced.
