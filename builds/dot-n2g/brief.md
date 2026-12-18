# Brief: dot-n2g

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-recheck on feat/dot-n2g-recheck-service. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-n2g`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-n2g --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-n2g question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-n2g/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-n2g/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-n2g images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-n2g/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-n2g report] ~/dev/dotfiles/builds/dot-n2g/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
dotfiles can install and enable a user service on Omarchy (systemd) and macOS (launchd) that runs `recheck.py --all --watch --interval 900` from the dispatch skill, and `task doctor` reports whether it is installed and running. The build adds tracked files, tasks and tests only. It never installs, enables or starts the live service.


## Read first
- `AGENTS.md` (this repo): "These files are live", "Omarchy", "Checks", and the rule that tracked files never contain a user name, host name or home path.
- Ticket dot-n2g: `docket show dot-n2g` in the main checkout.
- The precedent to copy: `backup/routine-backup.service` and `backup/routine-backup.timer`, the `backup-enable` task in `taskfiles/dotfiles.yml` (around line 85), and how `backup/first_run.py` checks the timer.
- The `doctor` task in `Taskfile.dist.yml` and the checks it already runs.
- `agents/claude-hooks/hook-python.sh`: the Python 3.14 lookup (`python3.14` first, which is Homebrew on macOS, then `python3`).
- The script: `~/.agents/skills/dispatch/scripts/recheck.py` (skills sk-z5v, merged as skills PR 180). Its flags: `--repo`, `--all`, `--watch`, `--interval` (default 900), `--go-state`, `--state-dir`, `--quiet`. It calls `docket` and `hc` through subprocess.
- On Omarchy, `systemctl --user show-environment` already puts `~/.local/bin` (hc) and the mise shims (docket) on PATH. A launchd agent on macOS gets a minimal PATH, so the agent must set one that finds Homebrew, `~/.local/bin`, and the asdf shims (or wherever `docket` lives on the Mac).


## Tickets
dot-n2g. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the task and file seams, red first:
1. The new tracked systemd unit parses (`systemd-analyze --user verify` on a copy, or an equivalent check that works in CI) and has Type=simple, Restart=on-failure, the exact ExecStart and WantedBy=default.target.
2. The launchd plist is valid (`plutil -lint` on macOS, or `python3 -c 'import plistlib'` load in CI), has KeepAlive and RunAtLoad, the same arguments, and no literal home path or user name in the tracked file.
3. The install task, run against a scratch `XDG_CONFIG_HOME`/`HOME` with `systemctl`/`launchctl` stubbed on PATH, refuses with a clear message when `recheck.py` is missing, and otherwise installs the right file and calls enable/load. It never touches the real user's service manager in tests.
4. The doctor check reports missing, installed-but-stopped and running from stubbed `systemctl`/`launchctl` output.
Also `writing-for-people` for the README or AGENTS.md line.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against dfce131b8e96736d5823a04e1097bcf330ec54aa: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Linux unit: `dispatch-recheck.service`, `Type=simple`, `Restart=on-failure`, `ExecStart=/usr/bin/python3 -I %h/.agents/skills/dispatch/scripts/recheck.py --all --watch --interval 900`, `[Install] WantedBy=default.target`, and `ConditionPathIsDirectory=/usr/share/omarchy` like the backup unit.
- macOS: a launchd user agent with the same arguments, KeepAlive and RunAtLoad, using Homebrew's Python 3.14. The tracked file holds no home path. If launchd needs absolute paths, render them at install time from a template.
- One install-and-enable task that picks the platform. It is not part of `task install` or `task sync`. The owner runs it by hand after merge.
- The task refuses when `~/.agents/skills/dispatch/scripts/recheck.py` is missing.
- Add a `task doctor` check, and a short README or AGENTS.md line for the new task.
- The live service is never installed, enabled or started by the build.


## Scope and boundaries
- Allowed: a new folder for the service files (for example `services/dispatch-recheck/` or next to `backup/`; pick one and say why), `taskfiles/dotfiles.yml`, `taskfiles/darwin.yml`, `Taskfile.dist.yml` (doctor), tests next to the new files and wired into `task ci:run`, README.md and AGENTS.md lines.
- Off limits: running `systemctl --user enable/start`, `launchctl load/bootstrap`, `task dot:symlink`, `install`, `sync` or the new task itself against the real user; the skills repo; docket; the routine-backup units; live Claude settings.
- There is no Mac in this session. Prove the macOS path with lint and stubbed tests, and list what stays unverified on a real Mac.
- No sibling builds in this repo.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-n2g devserve up`; otherwise use the launch owner dotfiles-recheck. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-n2g/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- The tests from every seam exist, failed before the change and pass after.
- No tracked file contains a home path or user name. `task dot:leaks` or the repo's leak check passes.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
  2. `nice -n 19 task --concurrency 4 ci:fmt:check` → passes
- The report gives the exact commands the owner runs after merge on each machine, and what each one should show.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-n2g --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-recheck. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
