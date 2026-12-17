# Brief: dot-77u

## Standing rules
- You are a build session. Your coordinator is the session in Herdr terminal t2b. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-unlisted-asks on fix/dot-77u-unlisted-asks. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-77u`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-77u --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by PID. Never `pkill`, `killall` or any kill by name or pattern (`pkill -f "mix phx.server"` stops every server on the machine and other sessions' previews too).
- A feature with states (a status, a mode, a flow with steps, a draft and published pair) is built on a declared state machine: read the `principles` skill's `state-machine-skeleton` before you write state logic. Server: a transition table as data and a pure step function. Browser JavaScript: an XState v6 machine on the newest beta (`npm view xstate dist-tags.beta`). A state decided by `if`/`case` outside the machine is a review finding.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2b "[dot-77u question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-77u/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2b "[dot-77u images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-77u/report.md, not inside this worktree. Then run `hc send t2b "[dot-77u report] ~/dev/dotfiles/builds/dot-77u/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When an owner chat or repo coordinator ends on a question in a checkout Docket does not list, the Stop reminder sends the question somewhere the owner will see it. Listed checkouts behave exactly as now.


## Read first
AGENTS.md in this worktree (Claude Stop hook section) and `docket show dot-77u` in the ticket main checkout. Then agents/claude-hooks/recorded-asks.py, agents/claude-hooks/coordinator.py (`docket_config`, `configured`, `stop_identity`) and agents/claude-hooks/test_recorded_asks.py. Read `docket question new --help` for how a question targets a checkout.


## Tickets
dot-77u. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
Test at the real hook: inert Stop event JSON on stdin, a fake transcript, a disposable home and config, and stubbed `hc` and `docket`. Extend the existing fixture. Capture each new case failing first. Use `tdd`.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against efaa96623dd1524c0078beb398a1d508800baa42: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Name the first listed checkout, in config order, that exists and has a docket.toml. Say in the reminder that this project is not shown in Docket, give that checkout's path, and ask for the title to name the project the question is about.
- If no usable checkout is listed, do not block: filing cannot reach the owner, so the question belongs in chat.
- In an unlisted checkout, a successful filing counts only when it clearly targets a listed checkout (a literal `cd` there, or an option docket supports). A plain `docket question new` there makes a card nobody sees, so it does not count.
- A cited question counts when it is open in the current checkout if listed, or in any listed checkout if not. Look up only the IDs or prefixes cited, with short timeouts. A slow or unreadable listed checkout must not hang or fail the hook.
- An unreadable or missing config keeps today's reminder and the once-per-turn limit. Never block twice in a turn. `configured` returns False both for an unlisted checkout and an unreadable config, so tell those apart without changing its meaning for other callers.
- The global coordinator, linked worktrees, builds, scratch sessions and subagents behave as now.


## Scope and boundaries
agents/claude-hooks/recorded-asks.py, test_recorded_asks.py, a small helper in coordinator.py if needed, and the Stop hook section of AGENTS.md. The repository is public: synthetic paths only. Leave stalled-go.py, the shell guards, live settings, the Docket config and Docket records alone. Never file a real question while testing.
Siblings: dotfiles-author (dot-19j) edits lint-approval.py and the Claude commit hook section. dotfiles-local-checks (dot-rrf) edits the Checks and Git hooks sections, task files and ci.yml. dotfiles-coord-path (dot-0iq) edits the Herdr section. Stay out of those.
Pi writes Bifrost state into .pi/ in this worktree and dprint in ci:run fails on it. Append exactly these lines at the very end of .gitignore after one blank line, as the other builds did: "# Pi model router state" then "/.pi/bifrost-*".
No install, push, PR or merge.


## Browser checks
None. No app or preview.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-77u devserve up`; otherwise use the launch owner dotfiles-unlisted-asks. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-77u/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- Tests that failed first cover: an unlisted checkout naming the first usable listed one, skipping a missing listed path, no usable listed checkout, a plain filing that does not count, a filing in the named checkout that does, a cited open question there, an unreadable config, and a slow listed checkout.
- Tests show the listed-checkout reminder text is byte for byte unchanged.
- With /opt/homebrew/bin first on PATH: the focused test file, `task ci:hooks`, `task -C 4 ci:run` and `git diff --check` pass. The machine is busy and guard tests have short time limits: rerun an unrelated failure alone and report both results.
- Commit locally with a conventional message containing (dot-77u) and no attribution trailer. Report the SHA, evidence, risks and remaining gaps.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
