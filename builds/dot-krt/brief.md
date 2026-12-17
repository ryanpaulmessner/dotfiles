# Brief: dot-krt

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/krt on fix/dot-krt-macos-guards. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-krt`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-krt --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-krt question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-krt/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-krt images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-krt/report.md, not inside this worktree. Then run `hc send t16s "[dot-krt report] ~/dev/dotfiles/builds/dot-krt/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The Claude guard tests (`task ci:run` and `task ci:hooks`) pass on macOS as well as Omarchy, with guards refusing the same commands on both. Today 35 tests fail on the Mac, so its fork cannot take upstream (ticket dot-krt; it unblocks dot-iiz).

## Read first
- `docket show dot-krt`; the Mac failure log `builds/dot-krt/mac-ci-fail.txt` in the main checkout (home paths replaced by `~`).
- AGENTS.md "Agent hooks" (Python 3.14 lookup: `hook-python.sh` tries `python3.14`, then `python3`), "Claude shell hook" (scratch rule: `/tmp/claude-<uid>/s/<12 digits>/scratchpad`).
- `agents/claude-hooks/hook-python.sh`, `docket-owner.py` (`scratch_root`, `scratch_literal`, `message_data`), `test_lint_approval.py`, `test_docket_owner.py`.
- `hc --skill` for running on the Mac: `hc exec --on work_mac` (60-second limit, exact output), `hc run --bg --on work_mac` for longer runs, `hc file write --on work_mac` / `hc put` to send files.

## Tickets
dot-krt. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `diagnosing-bugs` first: reproduce on the Mac before changing code, then `tdd`, `verify-before-claiming`.
- Reproduce: get your branch onto the Mac without pushing. Make a `git bundle` here, send it with `hc` and clone it into a throwaway folder on the Mac under `/tmp` (not inside `~/dev/dotfiles`, its worktrees or its Git data). Put `/opt/homebrew/bin` first on PATH there (Python 3.14 is `/opt/homebrew/bin/python3.14`; system `python3` is 3.9). Run the two failing test files, then the full tasks.
- Group 1, `test_lint_approval.py` (20): the hook under test says "Guards need Python 3.14 or newer". Find which environment the tests give the hook and why Homebrew drops out.
- Group 2, `test_docket_owner.py` (16): `test_chained_message_data`, `test_message_data`, `test_scratch_script`. Find the actual macOS difference (temp folder under `/var/folders`, `/tmp` linking to `/private/tmp`, uid 504, ownership or mode checks, `realpath`) rather than guessing.
- Every fix keeps a test that would fail on the platform it protects. The desktop suite must stay green.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against ee179b12fd4a7c80e7b93d69479ecb69dc10549d: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Fix the guard or the test, whichever is wrong. A test that assumes Linux paths gets fixed in the test. Real guard behaviour that differs on macOS (for example the scratch path rule refusing a real Claude scratchpad, or `hook-python.sh` missing Homebrew Python in a real Claude session) gets fixed in the guard, and AGENTS.md says what changed.
- Never loosen a refusal to make macOS pass. The same command must get the same allow or refuse decision on both platforms.
- Leave zsh files unformatted. No new registered command strings.

## Scope and boundaries
- `agents/claude-hooks/` code and tests, `hook-python.sh`, AGENTS.md. Nothing in the fork's own commits.
- On the Mac, work only in your throwaway `/tmp` clone. Do not touch `~/dev/dotfiles`, its worktrees, `~/.claude`, the Mac's Herdr terminals or any coordinator there, and remove your throwaway folder and any terminals you started when done. Do not run `task dot:symlink`, `task claude:hooks`, install or sync on either machine.
- Do not edit the docket or skills checkouts. Never run `gh pr merge` or approval commands for real.
- Expected refusals of your own malformed commands or of inline scripts naming record folders need no question; write such scripts with your file tool and run them by path.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-krt devserve up`; otherwise use the launch owner krt. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-krt/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- On the Mac, in your throwaway clone of the final commit, `task ci:run` and `task ci:hooks` pass; the report shows the actual tail of both runs.
- On the desktop, `task ci:hooks` and `task ci:run` pass in the worktree and leave it clean.
- The report gives the root cause of each failure group, says whether each was a test or a guard problem, and lists any guard behaviour that changes on either platform.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
