# dot-7zo.2: Herdr's own way to launch, watch and steer parallel agent builds

Researched 2026-12-12. Read-only: no config, skill or terminal was changed, and no `hc run`, `send`, `keys`, `kill` or `attach` was run.

**Recommendation:** adopt Herdr's native parent/child method (`hc run --bg` with a first task, reports by `hc send`, `hc wait --children`) and rewrite `dispatch` and `orient` as thin skills over it. Keep the offline `foreman` ticket and document commands. Drop the tmux scripts, the board events, the `foreman ask`/`wait` approval flow and the `foreman-wait` pi extension. Run three probes first (see "Probes before building").

Claims are marked **[V]** verified (I read the source or ran the read-only command) or **[I]** inferred.

## Sources

| Key | Source |
| --- | --- |
| HC | `hc --help`, `hc <command> --help`, `hc --skill` (hc 0.1.23, local) |
| APP | `herdr-app --help`, `herdr-app --skill`, `herdr-app commands`, `herdr-app ls` |
| AG | `~/.config/herdr-app/AGENTS.md` (written by the app on every start) |
| MODS | `~/.config/herdr-app/mods/{agents,worktree,workspace-status}/main.js` |
| TUI | `herdr --help`, `herdr worktree --help`, `herdr agent --help`, `herdr status` (herdr 0.9.5) |
| WEB | `https://herdr.dev/llms.txt`, `agent-guide.md` and the v0.9.5 docs it links (agent-automation, cli-reference, agents, socket-api, concepts, integrations, agent-skill, configuration) |
| HOUSE | `~/dev/utils/skills/skills/{dispatch,orient,foreman,flow,implement,using-git-worktrees,devserve}/SKILL.md`, `dispatch/scripts/pi-window`, `pi-wait`, `pi/foreman-wait/README.md`, `catalog.toml`, `~/dev/utils/foreman/{README,AGENTS}.md` |

## Two Herdr products are installed, and only one is in use

- **[V]** `herdr-app` (the window) plus herdr-core `hc` 0.1.23 is what is running: one live terminal `t1`, in space `dev`. (HC `server status`, APP `ls`)
- **[V]** `/usr/sbin/herdr` 0.9.5 is the older terminal multiplexer. Its server is not running (`herdr status`: "server: status: not running"). The hc manual says: "It is not `herdr`, the older terminal multiplexer."
- **[V]** `herdr worktree ...` and `herdr agent ...` talk to the multiplexer's socket, so they do not act on the app's spaces. AG says the app "does not read the TUI's config.toml".
- **[V]** The public docs at herdr.dev cover only the multiplexer. `hc`, herdr-core and `herdr-app` appear in none of the fetched pages. The authority for the app and core is the local manuals (HC, APP, AG).

So "Herdr's own way" for this setup means `hc` for orchestration and `herdr-app do` for what the person sees. The ticket's `herdr worktree` and `herdr agent` commands belong to the other product.

## What the house does today

All **[V]** from HOUSE.

| Area | Behaviour |
| --- | --- |
| Launch | `pi-window <name> <workdir> <brief> --bead <id> --report <path> -- --model <m>` opens a tmux window (or tagged pane) running `pi` under `zsh -ic`, with a fresh `--session-id`. |
| Naming | Kebab-case name, 31 characters at most, unique in the tmux session. Done marker is the name upper-cased plus ` DONE`. |
| Worktree | The coordinator picks the workdir. `using-git-worktrees` creates it (`git worktree add ... --no-track`, upstream check). One writer per worktree. |
| Brief delivery | Brief written to `foreman doc path brief <id> --next`. Its contents are pi's first message, or a one-line pointer once the model is pinned. |
| Identity | Exports `FOREMAN_ACTOR`, `FOREMAN_SESSION`, `FOREMAN_PARENT`, `FOREMAN_TICKETS`. Registers the session and records `dispatch` on the board. |
| Wait | `pi-wait` polls tmux scrollback every 5 s for the marker line. Exit codes: DONE, LIMITED (usage limit), BLOCKED (trust prompt), IDLE (600 s without change), EXITED, timeout, gone. |
| Attention | The `foreman-wait` pi extension posts `session_waiting` to the board on dialogs, questions and usage limits. |
| Steering | `tmux send-keys -l "<text>"` then Enter as a second command. `capture-pane` to read. `/model` and `/bifrost pin` typed into the pane. |
| Build-time questions | Builder runs `foreman ask decision` then `foreman wait` in its own shell. The answer arrives without pane input. |
| Approvals | `foreman ask review_ui`, `push`, `open_pr`, `merge`. The board worker performs the push. Agents never push. |
| Close-out | Read report, re-run the gate, check claims, `code-review`, rendered `ux-critique`, commit, try-it preview and walkthrough, push request, close ticket, remove previews, kill the window. |
| Board | Stages (dispatch, progress, report, review, changes, commit), Needs-you inbox, session rows. Postgres and Phoenix, now parked. |
| Orient | Reads systemd units, the inbox, both tmux servers, `ready-repos.py`, unpushed branches, stale previews. |
| Tickets and documents | `foreman new/show/ready/update/close/check` and `foreman doc path` work from the checkout without a server. |
| Model policy | Billing and fallback rules for pi models, usage-limit handling, three-round stuck-review rule. |
| Previews | `devserve up/down`, owner taken from `FOREMAN_SESSION`. |

## What Herdr offers

All **[V]** from HC unless marked.

- **Launch with a first task:** `hc run --bg --name <name> --cwd <dir> <program> "<task>"`. The manual says to put the first task in `run` because "a send to a booting agent can be dropped", and to check `first_message.sent` in the result.
- **Parent and child:** a terminal started from inside another is its child. Children end when the parent's program ends unless started with `--outlive-parent`. `--keep` recovers a lost terminal in place.
- **Reports are pushed to the parent:** the child runs `hc send $PARENT "<result>"`. The text arrives as the parent's next input, tagged `<hc from="t7 review">...</hc>`. hc itself types a note into the parent when a child is blocked, errors or exits (`--no-notify` turns that off).
- **Wait:** `hc wait --children any|all`, `hc wait <t>`, `hc wait <t> --output X`. Default check-in is 180 s (`--timeout`, config `wait_timeout`). The manual forbids sleep, polling and wait loops in one tool call.
- **Steer:** `hc send <t> "<text>"` (pastes and presses Enter, holds for a person's unfinished draft, refuses a blocked terminal unless `--force`), `hc send --wait`, `hc keys <t> down enter`, `hc interrupt <t>`.
- **Read:** `hc read <t> --lines N`, `hc get <t>` (status, turn, `first_message`, per-subagent `records`), `hc ls --label k=v`.
- **Status:** `idle`, `working`, `done`, `blocked`, `error`, reported by the program over OSC 7501. "Do not guess status from screen text."
- **Events:** `hc events --children-of <t> --label k=v` streams changes as JSON lines.
- **Labels:** `hc label <t> k=v`, `hc ls --label`, `hc events --label`. Free-form, so ticket ids can ride on a terminal.
- **Templates:** Markdown files in `~/.config/herdr-core/templates/<name>.md` with `name`, `description`, `command` frontmatter and a body of instructions. `hc run <template> "<task>"` joins body and task into the first message. None are installed (`hc templates` returns `[]`; the directory does not exist).
- **Clean up:** `hc kill <t>` then `hc rm <t>`.
- **Machines:** `hc run --on <machine>`, `hc exec --on`, `hc file read|write|edit --on`.

From APP and AG:

- **Visibility:** a child with no pane is hidden from the tab area but listed in the sidebar under its parent. `terminal.peek` opens one and `terminal.keep` gives it a pane. A terminal labelled `herdr.space=<id>` (and optionally `herdr.tab=<id>`) appears in that space. "An id Herdr doesn't know becomes a new space or tab."
- **A space per build:** `herdr-app do space.new --name eng-123 --folder <dir> --argv '["claude"]' --task "..." --focus false`.
- **Attention:** a space's status is its most urgent agent (blocked, then done, then working, then idle). The agents list shows a "Needs you" badge for blocked. A sound plays and a toast is posted when an agent needs the person or finishes unseen. `settings.json` has `sounds.enabled: true`.
- **Worktrees:** the shipped `worktree` mod offers New, Open and Remove worktree from the space and + menus. Checkouts go to `<worktrees.directory>/<repo>/<branch>`, default `~/.herdr/worktrees`. The sidebar nests worktree spaces under their repo and shows branch, ahead/behind and uncommitted changes. The mod runs `git worktree add -b <branch> <path> HEAD` and `git worktree remove` (MODS). Its props accept `{branch, tab?, argv?}` to make one at once.
- **Not offered:** no tickets, board, review, commit, push or pull-request workflow in HC, APP, AG or WEB. **[V]** by search of all four; the only human gate is the `blocked` status.

## House behaviour against Herdr coverage

| House behaviour | Herdr-native | Verdict |
| --- | --- | --- |
| Open a build session in a named place | `hc run --bg --name <n> --cwd <worktree> pi ...` | Native [V] |
| Unique name, 1 to 32 characters | `--name` is "unique among live terminals: 1-32 of a-z 0-9 - _" | Native [V] |
| Deliver the brief as first message | Task argument to `hc run`, with `first_message.sent` in the result | Native [V] |
| Standard brief boilerplate | A `builder` template file | Thin: one template file [V format, I fit] |
| Record coordinator and builder link | Parent is recorded by the core | Native [V] |
| Ticket ids on the session | `--label ticket=<id>` | Native [V] |
| Wait for done | Builder's `hc send <parent>`, plus `hc wait --children any` | Native [V] |
| Done marker scraped from scrollback | Not needed: status and reports replace it | Drop [I] |
| Detect trust prompt, exit, error | `blocked`, `error` and exit notes typed into the parent | Native [V], if pi reports status (probe 1) |
| Detect usage limit | No named state. Likely surfaces as `error` or `idle` | Thin: read the screen on those states [I] |
| Detect idle with a question on screen | `done` or `idle` turn end returns the wait | Native [I] |
| Send follow-up work | `hc send --wait <t> "<text>"` | Native [V] |
| Text and Enter as two commands | `hc send` does both and holds for a draft | Native [V] |
| Read the session | `hc read <t> --lines 200` | Native [V] |
| Switch model mid-session | `hc send <t> "/model <m>"`, `hc keys` for the picker | Thin: keep the rule, change the commands [I] |
| Pane builds inside an epic coordinator | Children of that coordinator's terminal | Native [I] |
| See builds at a glance | Sidebar agents list with helpers under the parent, "Needs you" badge | Native [V] |
| Person told a build needs them | Sound and toast | Native [V] |
| Give a build its own visible space | `--label herdr.space=<id>` or `space.new --argv --task --focus false` | Native [V] |
| Create a worktree | Worktree mod (person), or `git worktree add` (agent) | Thin: keep `using-git-worktrees`, point its directory at `worktrees.directory` [V mod, I agent path] |
| Remove a worktree | Worktree mod (person), or `git worktree remove` | Same |
| Tear down a build | `hc kill <t>; hc rm <t>` | Native [V] |
| Build-time decision card with options | Builder sends the question to the parent; the coordinator asks the user in chat | Thin, and weaker: no card, no options, no timeout record [I] |
| Screenshot or try-it review card | None | No equivalent [V] |
| Push, open PR, merge through a worker | None | No equivalent [V] |
| Board stages and history | Labels plus ticket notes at most | No equivalent [V] |
| Needs-you inbox across repos | Sidebar "Needs you" covers blocked agents only | Partial [V] |
| Tickets, ready frontier, document paths | None. `foreman` CLI still works offline | Keep the CLI [V] |
| Close-out checks, review, commit | None | Thin skill (house content, no tmux in it) [V] |
| Model billing and fallback policy | None | Thin skill [V] |
| Preview cleanup by owner | None. `devserve` reads `FOREMAN_SESSION` | Keep; pass the variable in the launch command [I] |
| Orient: units, tmux servers | `hc ls`, `herdr-app ls`, `hc server status` | Rewrite, much shorter [I] |
| Orient: frontier, unpushed, stale previews | None | Keep those parts [V] |

Two details the port must respect:

- **[V]** `hc run` has no `--env` flag (`hc exec` has one). Variables such as `FOREMAN_SESSION` must go in the command, for example `hc run ... -- env FOREMAN_SESSION=<n> pi ...`.
- **[V]** Children end with their parent. A build that must survive the coordinator session ending needs `--outlive-parent`, and `--keep` if it should come back after a core loss.

## Candidate designs

### A. Native only

Delete `dispatch` and `orient`. The coordinator follows `hc --skill`. Briefs, close-out and model policy move to a few lines in `AGENTS.md`.

- For: least to maintain. Tracks Herdr as it changes.
- Against: loses the close-out discipline (gate re-run, claim checks, review, rendered check, commit rule) and the model billing policy, which are the parts of `dispatch` that have nothing to do with tmux. `AGENTS.md` is the wrong size for them.

### B. Thin skills over hc (recommended)

- `dispatch` keeps its brief template, model policy and close-out steps 6.1 to 6.5 and 6.7. Launch, wait, steer, read and teardown become `hc` commands. The brief's "print the marker" line becomes "write the report, then `hc send <coordinator> "<report path>"`".
- One `builder` template in `~/.config/herdr-core/templates/` (tracked in dotfiles) carries the standing rules, so each brief holds only the ticket-specific slots.
- Each build is launched with `--label ticket=<id>` and `--label herdr.space=<build name>`, so it is both a recorded child and a visible space. **[I]** that one launch can carry both; AG documents each separately.
- `orient` shrinks to `hc ls`, `herdr-app ls`, `ready-repos.py`, the unpushed read and the stale-preview read.
- `foreman` skill keeps the ticket and document sections and loses board events and ask/wait.
- Deleted: `pi-window`, `pi-wait`, `pi-pane`, `scratch-pane-check.py`, `foreman-send`, `pi/foreman-wait`.
- Build-time questions go to the coordinator by `hc send`; the coordinator asks the user in chat. Pushes are done by the user, which the house hooks already enforce.
- For: keeps the house judgment, removes about all of the tmux and polling code, and uses pushed reports instead of scrollback scraping.
- Against: approvals lose their durable record and option cards. A coordinator that is not running cannot receive a question.

### C. Full port with the board

Restart foreman and replace its tmux adapter and the dispatch scripts with hc equivalents, keeping stages, cards and the push worker.

- For: nothing is lost. Approvals stay durable and auditable.
- Against: the largest job by far. It keeps two systems that both track sessions and attention, and the board's session monitor and Continue action are tmux-bound today (`foreman-tmux.service`, explicit tmux socket selection in the `foreman-wait` README). It contradicts the decision to park foreman.

A middle step exists if approvals turn out to be missed: bring back only `foreman ask`/`wait` later, with B in place. Nothing in B blocks that.

## Probes before building

Each is one short run in a scratch terminal, by the user or with their go-ahead.

1. **Does pi report OSC 7501 status under hc?** `hc wait`, the "Needs you" badge and the blocked note all depend on it. The public docs list Pi as having a state-reporting integration for the multiplexer (WEB, integrations page); nothing local confirms it for hc. Not verified. Check: start pi with `hc run --bg`, then `hc get <t>` and look for `reported: true` and a `status`.
2. **Does pi's "Trust project folder?" prompt show as `blocked`?** `pi-wait` exit 6 exists because this prompt stalls unseen builds in new worktrees.
3. **Does one `hc run` with both a parent and a `herdr.space=<new id>` label produce a new visible space while staying a child?** Design B's visibility depends on it.

## Provenance of the pattern

- **[V]** `dispatch`, `orient`, `foreman` and `devserve` carry `<!-- house: own -->` and have no `from` in `catalog.toml`. The coordinator-and-pi-windows factory is the user's own design, not taken from a collection.
- **[V]** `flow` is "house: own; router replacing ... `pstack:pstack/skills/poteto-mode@850d7f2`". `catalog.toml` lists `poteto-mode` as a `[[drop]]`: "poteto's personal working-style bundle; routing is replaced by the house router flow".
- **[V]** `implement` merges `pstack:pstack/skills/swarm` with superpowers' `subagent-driven-development` and `dispatching-parallel-agents`. That is where the house rules "every brief stands alone", PASS/ISSUES/BLOCKED with evidence, and one worktree per implementer come from.
- **[V]** pstack is the Cursor plugin set (`https://github.com/cursor/plugins`, `pstack/` subtree). Its `poteto-mode` has an "Orchestrate" playbook (one coordinator chat, many subagents, stacked PRs) and `swarm` fans out Cursor `Task` workers. Both use Cursor's subagent tool and cloud environments, not terminal sessions.
- **[I]** So the idea of a coordinator with standalone briefs and evidence-bearing reports is shared with poteto-mode and superpowers, but the mechanism (named terminal sessions, a board, approval cards) is house-built. Herdr's parent/child model is the closest outside match to that mechanism.

## Not checked

- No agent was launched, so every `hc` behaviour above is from the manuals, not from a run.
- `herdr.dev/llms-full.txt`, the install page and the add-support page were not fetched.
- The foreman app source was not read beyond `README.md` and `AGENTS.md`; the claim that its session monitor is tmux-bound rests on the README and the `foreman-wait` README.
