# Brief: dot-wzh

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-pi-packages on feat/dot-wzh-pi-packages. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-wzh`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-wzh --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-wzh question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-wzh/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-wzh/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-wzh images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-wzh/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-wzh report] ~/dev/dotfiles/builds/dot-wzh/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Pi loads only the house-guard package. `pi-subagents`, `pi-jev`, `pi-jev-eye`, `pi-jev-compaction`, `pi-jev-route` and `pi-jev-lens` are gone from what Pi loads, and `grep`, `find` and `ls` come back through `defaultTools`. Omarchy's skills stay out of builds. Starting `pi` interactively, and the way dispatch starts builds, prints no "Extension issues" block and no "Warning:" line. `task pi:settings` applies this on install and sync, and `task doctor` reports drift.


## Read first
- `AGENTS.md` (this repo): "Agent hooks" (`task pi:settings` merges `agents/pi/settings.json`, owning only its keys).
- Ticket dot-wzh: `docket show dot-wzh` in the main checkout, especially the notes from 2026-12-19 (scope from skills sk-52z.6 and the owner's answers dot-q-843e8ee3a871f1c1 and dot-q-772477d732f9bd96).
- Skills ticket sk-52z.6: `docket show sk-52z.6` in `~/dev/utils/skills`. It's the end-state check skills will run after merge.
- Skills research: `~/dev/utils/skills/builds/sk-52z.2/report.md` (pi-subagents), `sk-52z.4/report.md` (current settings), `sk-52z.5/report.md` (lens).
- `agents/pi/settings.json`, `scripts/pi-settings.py`, `scripts/test_pi_settings.py` (dot-9zk, PR 118).
- Pi's own docs for `packages`, `defaultTools` and skill loading: `pi --help` and the installed Pi package's README and docs. Probe; don't guess the keys.


## Tickets
dot-wzh. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at `scripts/pi-settings.py`'s command-line seam, with a scratch `HOME`, red first:
1. A settings file with today's seven packages becomes one with only the house-guard entry, and gains `defaultTools` including `grep`, `find` and `ls` plus Pi's existing default tools.
2. `--check` reports drift when an extra package is listed or a tool is missing, and reports current otherwise.
3. Keys the fragment doesn't own are left alone.
Then an end-to-end check against a scratch `HOME` copy of the real Pi setup (never the live `~/.pi`): `pi` starts with no "Extension issues" block or "Warning:" line, and `grep`, `find` and `ls` are available. Capture both outputs.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against a014414f6a294ec8bf11ee116cad824a2543ddac: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Remove: pi-subagents, pi-jev, pi-jev-eye, pi-jev-compaction, pi-jev-route, pi-jev-lens. Keep: house-guard. This is the owner's call; don't revisit it.
- The fragment owns the `packages` list outright, so the list is exactly what's tracked. Keep the house-guard entry as the relative path Pi uses today (`../../dev/utils/skills/pi/house-guard`). No user name, host or absolute home path in tracked files.
- Leave `~/.pi/agent/npm` installs alone. Don't uninstall anything. `task doctor` lists npm packages there that the tracked list doesn't load, as a note, not a failure. The owner prunes them.
- Omarchy skills out of builds: find how Pi loads them (settings key, skill paths or `env`). Prefer a settings key in the fragment. If the only lever is in skills' dispatch launcher, report that, don't change skills, and the coordinator routes it.


## Scope and boundaries
- Allowed: `agents/pi/settings.json`, `scripts/pi-settings.py`, `scripts/test_pi_settings.py`, the doctor check in `taskfiles/`, and one line in this repo's `AGENTS.md` if the Pi settings sentence changes.
- Off limits: live `~/.pi` (never write it; use a scratch `HOME`), `task pi:settings` against the real home, `task dot:symlink`/`install`/`sync`, the skills repo, and npm installs.
- No sibling builds in these files.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-wzh devserve up`; otherwise use the launch owner dotfiles-pi-packages. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-wzh/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests for seams 1–3 exist, and seam 1 failed before the change.
- Before and after start-up output from the scratch home is in the report (Pi's start-up gets quieter).
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-wzh --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-pi-packages. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
