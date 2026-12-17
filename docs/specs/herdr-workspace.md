# Herdr workspace

Status: approved by Ryan 2026-12-12.

Map: `tickets/dot-7zo.md`. Research: `builds/dot-7zo.1/report.md` to `builds/dot-7zo.4/report.md`.
Repos touched: `~/dev/dotfiles`, `~/dev/utils/skills`, and the root `~/dev/AGENTS.md`.

## Goal

The Herdr app is the default agent workspace on Omarchy: its user-owned config is tracked in dotfiles and
installable on a fresh machine, coordinators launch and follow pi builds through `hc` with no tmux and no
foreman service, and the shell works the same inside Herdr and inside tmux.

## Why

Ryan now works inside the Herdr app and wants it to be efficient and reproducible. The foreman factory is
parked, so the skills that launched builds through its board and tmux windows have nothing to talk to.
Success: he can start a coordinator in Herdr, have it dispatch builds he can see and steer in the app, and
rebuild the same setup on a fresh Omarchy install from dotfiles. tmux keeps working from a plain Ghostty
window.

## Non-goals

- Uninstalling foreman, deleting its release, config, databases or unit files, or stopping system Postgres.
- A board, cards, or any replacement for foreman's approvals. Questions and approvals happen in chat.
- The ticket tracker and its views. That is the docket effort (`tickets/dot-vi4.md`). Tickets stay on the
  offline `foreman` ticket verbs until docket replaces them.
- Custom Herdr keybindings, layouts, mods or a tmux-style key map. The app keeps its shipped keys.
- macOS. Its dotfiles behaviour must not change.
- Removing tmux or its plugins, or integrating tmux with Herdr.
- Cleaning the stale beads section of the dotfiles `AGENTS.md`, or the `lefthook.yml` pre-push gap.
- Writing a factory in the Open Factory Spec format.

Anti-goal: an agent that reaches for the foreman service, or a build that runs where Ryan cannot see it.

## Decisions

Already done before this spec, recorded so the build does not redo them: the three `foreman-*` user
services are stopped and disabled; skills commit `5db2b62` removed board instructions; the pi
`foreman-wait` and `pi-web-search` packages are out of pi's settings; the `FOREMAN_TOKEN_FILE` export is
commented out; app telemetry is off; the Omarchy theme is active in the app; the old multiplexer's
antigravity hook is removed.

### Herdr config in dotfiles

1. (user) The Herdr app with herdr-core is the primary surface. The pacman `herdr` multiplexer stays
   installed and unused.
2. (user) Tracked, user-owned files: in the app's config folder `settings.json`, `AGENTS.local.md`,
   `programs.json`, and any layouts, mods and themes Ryan creates; in herdr-core's config folder
   `config.toml` and `templates/`. Everything else in those folders is Herdr's and stays untracked.
3. (agent call) `keys.json` is tracked only once Ryan customizes it. Herdr treats any edit to it as
   taking ownership, after which new default shortcuts stop arriving.
4. (agent call) The multiplexer's hand-written `config.toml` is tracked too; it is existing work and
   costs one file.
5. (agent call) Mechanism: each of the three folders becomes a dotfiles `config/<tool>/` directory linked
   the way every other tool is, with an allow-list ignore file inside it (ignore everything, un-ignore the
   tracked files). On Omarchy the three names join the list of directories `dot:symlink` replaces.
   Before a folder is linked, its existing contents move into the dotfiles directory, so the app's own
   state and shipped files survive behind the ignore file; nothing is left for the app to regenerate.
   This must be proven on the live app before it is kept: see Acceptance checks and Ask-first.
6. (agent call) `AGENTS.local.md` is created with Ryan's standing notes for agents that customize Herdr:
   the app is primary, tmux is separate, which files are tracked, and that shipped layouts and mods are
   cloned before editing.
7. (user) A fresh Omarchy machine gets Herdr from Omarchy's `herdr-app` and `herdr-core` packages through
   the existing package task. The curl installer is not used by dotfiles. (agent call) On a machine where
   `herdr-app` is already installed some other way, as this one is, the task leaves it alone.
8. (user) Tracked `settings.json` keeps telemetry off and the Omarchy theme following the system theme.

### Shell

9. (user) `ELIXIR_EDITOR`, `PLUG_EDITOR` and `ECTO_EDITOR` open Neovim at the file and line in both
   places: inside tmux as the popup they are today, inside a Herdr terminal in a new Herdr pane or float.
   Outside both they fall back to plain Neovim in the current terminal.
10. (user) Deleted as dead: the `fta` and `ftk` functions, the `tat` key binding, the unused sesh config,
    and the `muxconfig` alias.
11. (user) Deleted because they restart foreman: the `coord` function and the airmux coordinator layout.
12. (user) tmux, its config and its plugins are otherwise unchanged.

### Build sessions

13. (user) `dispatch` and `orient` are rewritten as thin skills over `hc`. The coordinator is a Claude Code
    session; builds are pi. The house content of `dispatch`
    stays: the brief template, the model and billing policy, the usage-limit rules, the three-round
    stuck-review rule, and the close-out checks (re-run the gate, confirm claims, code review, rendered
    UI critique, commit when authorized).
14. (user) A build is a pi agent started by the coordinator with `hc run --bg` in the build's worktree.
    It is a child of the coordinator's terminal, shown in its own Herdr space named after the build, and
    labelled with its ticket id.
15. (agent call) Builds are started so they outlive the coordinator's session; recovery after a
    herdr-core loss is best effort. The report file is the source of truth and the `hc send` message is
    only the prompt to read it. A coordinator that restarts finds its builds by label, reads any report
    files already written, and sends each live build its new address to report to.
16. (user) The brief is the build's first message. The build writes its report to the path the brief
    gives, then tells the coordinator with `hc send`. The printed done marker and scrollback scraping go.
17. (user) A build never asks the user directly. It sends its question to the coordinator; the
    coordinator asks Ryan in chat and sends the answer back.
    Until docket ships, the coordinator may also post the question to the interim questions view in
    Herdr, which sends Ryan's answer back to the asking session. When docket ships, questions become
    docket records with history; that change belongs to the docket spec, and `dispatch` then follows it.
18. (user) Builds never push. At close-out the coordinator pushes the feature branch and opens a PR; main
    and master are never pushed. A PR is merged only after the owner selects Approve for that PR on
    docket's Pull requests screen. Agents never ask for merge approval.
19. (agent call) The standing rules every brief repeats today (report path discipline, how to report, how
    to ask, never push, one writer per worktree) live once, as a block in the `dispatch` skill that the
    coordinator puts at the top of each brief. No herdr-core template is used: a template fixes the
    model in its command, and the model is chosen per build and can change mid-build.
20. (agent call) Deleted from the skills repo: the tmux launcher and wait scripts, the pane helpers, the
    board sender script, the pi `foreman-wait` extension and the session-launch templates. `devserve`
    keeps reading its owner name from the same environment variable, which the launch command sets.
21. (agent call) `orient` reads live state from `hc` and the app (`hc ls`, `herdr-app ls`), keeps its
    ready-ticket, unpushed-branch and stale-preview reads, and drops every systemd, board and tmux read.
22. (agent call) Agent context: the root `~/dev/AGENTS.md` line about build sessions says they run as
    Herdr terminals through `dispatch`; the dotfiles `AGENTS.md` gains a short Herdr section (two
    products, which is primary, tracked files, the app's own manual as the authority). Skills tell agents
    to read `hc --skill` before driving terminals; its text is not copied into the house skills.

### Build session states (coordinator's view)

| State | Meaning |
| --- | --- |
| launching | `hc run` returned; the first message is not yet confirmed sent |
| working | Herdr reports the build working |
| needs coordinator | Herdr reports it blocked, or its question arrived by `hc send` |
| reported | Its report message arrived and the report file exists |
| in review | The coordinator is running close-out checks |
| failed | Herdr reports an error, the program exited, or a usage limit stopped it |
| closed | Close-out finished or the build was abandoned; terminal removed |

| Event | From | To |
| --- | --- | --- |
| first message sent | launching | working |
| first message not sent | launching | failed |
| blocked status, or question received | working | needs coordinator |
| coordinator sends an answer | needs coordinator | working |
| report received and file exists | working | reported |
| done status with no report | working | needs coordinator |
| coordinator starts close-out | reported | in review |
| review returns findings | in review | working |
| review passes and commit is authorized | in review | closed |
| error, exit or usage limit | working, needs coordinator | failed |
| coordinator continues it (new model or fix) | failed | working |
| Ryan abandons it | any but closed | closed |

Rules, in Ryan's terms:

- A build never pushes, opens a PR or merges. Only the coordinator pushes, and only a feature branch.
- A build is never waiting where Ryan cannot see it: a build in "needs coordinator" is raised to him in
  the coordinator's same turn.
- "Done" from Herdr is not a report. Only a report message with an existing report file is.
- A build's terminal is removed only after close-out or an explicit abandon.
- One build per worktree.
- A failed build is never silently restarted more than the usage-limit rule allows; otherwise Ryan decides.

## Acceptance checks

1. Baseline today: inside a Herdr terminal the `ELIXIR_EDITOR` command exits 1. After: running it there
   opens Neovim at the given file and line; running it inside tmux still opens the popup.
2. After `task dot:symlink` on this machine, the three Herdr config folders are links into dotfiles. Quit
   and reopen the Herdr app, change a setting in its Settings screen, then: the links are still links,
   the setting change appears as a diff to tracked `settings.json`, and `git status` shows no other Herdr
   file.
3. `zsh -ic 'echo ok'` starts cleanly; `type fta ftk coord muxconfig` reports all four missing;
   `task ci:run` passes.
4. The Omarchy package list in the task files names `herdr-app` and `herdr-core`, and no other
   platform's list does. Running the package task on this machine leaves the existing Herdr install
   untouched (same `herdr-app --version` before and after).
5. End to end, from a coordinator session inside Herdr, on a scratch ticket in a scratch worktree:
   the coordinator dispatches a build; the app shows a new space for it; `hc ls` filtered by the ticket
   label lists it with the coordinator as parent; the build's report arrives in the coordinator as an
   `hc` message and the report file exists at the briefed path; close-out runs; the terminal and space
   are gone afterwards. No tmux server was started and no `foreman` command other than ticket and
   document verbs ran (checked from the coordinator's transcript).
6. In that same run, the build is made to ask a question: the coordinator shows it to Ryan in chat, and
   his answer reaches the build without Ryan typing into the build's terminal.
7. Try to make pi show its trust prompt in a fresh worktree, without editing pi's trust settings, and
   record what Herdr reports. If the prompt appears and Herdr says "blocked", the coordinator raises it.
   If it appears with any other status, or cannot be reproduced, the check passes when the skill names
   the fallback: a build that stops without a report goes to "needs coordinator" and is read and raised.
8. `orient` run while that build is live lists it with its ticket and state, and names no foreman unit.
9. In the skills repo: the check script passes; no tmux launcher, wait script or `foreman-wait` extension
   remains; a search of the skills for foreman service verbs finds none.
10. `systemctl --user is-enabled foreman-web foreman-worker foreman-tmux` still prints `disabled` three
    times, and the foreman release directory is untouched.

## Verification plan

- Seam 1, the live Herdr app with a real pi build (checks 5 to 8). This is the highest seam and the only
  one that proves the skills; it is run by the coordinator with Ryan watching, not automated.
- Seam 2, the shell (checks 1, 3, 10): commands run in a Herdr terminal and in a tmux session.
- Seam 3, the dotfiles task and git (checks 2, 4): run the task, restart the app, read `git status`.
- Seam 4, the skills repo gate (check 9): its existing check script plus a text search.
- A screenshot of the app with the build's space (`herdr-app shot`) is kept as evidence for check 5.

## Ask-first boundaries

- Replacing this machine's running curl-installed Herdr with the Omarchy packages, or anything that
  stops or restarts herdr-core. Coordinator sessions run inside it.
- Linking the app's live config folder. The app must be closed while it is swapped, so Ryan does it or
  says when; a builder never quits the Herdr app itself.
- Falling back from the directory link to another mechanism if check 2 fails.
- Changing the app's update setting, or systemd lingering.
- Any custom keys, layout or mod.
- Starting, uninstalling or reconfiguring foreman; stopping Postgres.
- Editing `AGENTS.md` in repos other than dotfiles and the root.
- Pushing main or master, or merging a PR Ryan has not approved.

## Left to the builder

- The exact Herdr command the editor variables use (pane, float or tab), chosen by trying them.
- The wording of the `builder` template and of `AGENTS.local.md`.
- The label names beyond the ticket label and the space label.
- How `dispatch` detects a usage limit from a failed or idle build.
- The shape of `orient`'s output.
- The contents of the allow-list ignore files.
