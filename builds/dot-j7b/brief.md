# Brief: dot-j7b

## Standing rules
- You are a build session. Your coordinator is the session in Herdr terminal t2b. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-recheck-sync on chore/dot-j7b-upstream-recheck. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-j7b`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-j7b --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by PID. Never `pkill`, `killall` or any kill by name or pattern (`pkill -f "mix phx.server"` stops every server on the machine and other sessions' previews too).
- A feature with states (a status, a mode, a flow with steps, a draft and published pair) is built on a declared state machine: read the `principles` skill's `state-machine-skeleton` before you write state logic. Server: a transition table as data and a pure step function. Browser JavaScript: an XState v6 machine on the newest beta (`npm view xstate dist-tags.beta`). A state decided by `if`/`case` outside the machine is a review finding.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2b "[dot-j7b question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-j7b/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2b "[dot-j7b images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-j7b/report.md, not inside this worktree. Then run `hc send t2b "[dot-j7b report] ~/dev/dotfiles/builds/dot-j7b/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Bring this fork up to date with upstream through at least d88640e (take everything through upstream/master, now 5203a03, unless a commit must be left out) so the dispatch recheck watcher can run as a launchd agent on this Mac. Fix whatever the launchd half needs on macOS. Do not enable or load the agent.


## Read first
AGENTS.md in this worktree and `docket show dot-j7b` in the ticket main checkout. Then, from `upstream/master` (remote `upstream`, already fetched): services/dispatch-recheck/ (service.sh, dispatch-recheck.plist, test_service.py), the `dot:dispatch-recheck-enable` task and doctor check in taskfiles, and upstream builds/dot-n2g/report.md and builds/dot-fhe/pr.md for what upstream tested. The last fork sync, builds/dot-4dg/pr.md in the main checkout, shows the expected record of adopted and adapted changes.


## Tickets
dot-j7b. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
Extend services/dispatch-recheck/test_service.py with stubbed `launchctl`, `plutil` and `uname` on PATH for any Mac fix, failing first. Use `tdd` for each fix. Merge conflicts need no new tests beyond keeping both sides' tests passing.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 210b7477788ff2cddb7d9b260edc7043dbacdd93: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Merge `upstream/master` into the branch with a normal merge commit (conventional message, for example `chore(dot-j7b): merge upstream through 5203a03`). Never rebase or squash upstream history.
- Keep this fork's own changes where they conflict, and take upstream's when it is the same fix. Record each conflict and how it was resolved.
- Mac checks, all read-only: run the service script under macOS `/bin/bash` 3.2 as well as Homebrew bash; `plutil -lint` the rendered plist; render the plist to a scratch directory and check that its PATH finds `~/.cargo/bin/docket` and `~/.local/bin/hc` with no mise or asdf shim ahead of them, and that the interpreter is `/opt/homebrew/bin/python3.14`. Fix the template or script in this fork where launchd on macOS needs it.
- Never run `launchctl bootstrap`, `bootout`, `load`, `unload`, `kickstart` or `task dot:dispatch-recheck-enable` for real, and never write to `~/Library/LaunchAgents`. Enabling is a later owner step after merge and after the skills coordinator confirms recheck.py is installed.
- Each Mac fix is listed in the report under `## Upstream notes`, with file, cause and fix, in words the coordinator can forward to the upstream coordinator. Do not message upstream yourself.


## Scope and boundaries
The merge, services/dispatch-recheck/, taskfiles and AGENTS.md or README lines the merge brings. The repository is public: no machine paths, user names or host names in tracked files; use `$HOME` forms. Leave work Git identity, `.local` overrides, live settings, the Docket config and records, and other repos alone.
A sibling build, dotfiles-linked-guards (dot-22c), is editing agents/claude-hooks (the shell guard and its helpers). Take upstream's agents/claude-hooks changes as the merge gives them, but do not otherwise edit agents/claude-hooks.
Upstream tickets/ and builds/ files come with the merge; do not edit them by hand.
Run tests with `python3 -B` so no `__pycache__` is left in the worktree.
No install, push, PR or merge into master.


## Browser checks
None. No app or preview.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-j7b devserve up`; otherwise use the launch owner dotfiles-recheck-sync. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-j7b/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- `git merge-base --is-ancestor d88640e HEAD` succeeds, and the report lists every upstream commit left out (expected: none) with its reason.
- Each Mac fix has a test that failed first; test_service.py passes under Homebrew python3.14.
- The rendered plist passes `plutil -lint`, and the report shows its PATH and interpreter lines with `$HOME` in place of the home path.
- With /opt/homebrew/bin first on PATH: `task ci:hooks`, `task -C 4 ci:run`, `task ci:fmt:check` and `git diff --check` pass. The machine can be busy and guard tests have short time limits: rerun an unrelated failure alone and report both results.
- Commit locally with conventional messages containing (dot-j7b) and no attribution trailer. Report the SHAs, the conflict list, the Mac checks, `## Upstream notes`, risks and remaining gaps.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
