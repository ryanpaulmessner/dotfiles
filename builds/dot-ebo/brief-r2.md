# Brief: dot-ebo

## Standing rules
- You are a build session. Your coordinator is the session in Herdr terminal t16. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-email on feat/dot-ebo-work-email. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-ebo`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-ebo --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by PID. Never `pkill`, `killall` or any kill by name or pattern (`pkill -f "mix phx.server"` stops every server on the machine and other sessions' previews too).
- A feature with states (a status, a mode, a flow with steps, a draft and published pair) is built on a declared state machine: read the `principles` skill's `state-machine-skeleton` before you write state logic. Server: a transition table as data and a pure step function. Browser JavaScript: an XState v6 machine on the newest beta (`npm view xstate dist-tags.beta`). A state decided by `if`/`case` outside the machine is a review finding.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16 "[dot-ebo question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-ebo/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16 "[dot-ebo images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-ebo/report-r2.md, not inside this worktree. Then run `hc send t16 "[dot-ebo report] ~/dev/dotfiles/builds/dot-ebo/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Prevent an agent commit with a missing or incorrect work email in a work checkout while preserving personal-repository behavior. Keep all existing staged-content and approval checks.

## This round
Important review finding at 4bdd8e7 in agents/claude-hooks/lint-approval.py lines 274–324 and 352. With a matching work checkout, I verified Git selects the wrong user.email in all three cases below, yet the hook returns 0. Use disposable repositories and synthetic data.
- Set TEST_ADDRESS to a mismatched value and use git --config-env=user.email=TEST_ADDRESS commit -m probe.
- Set GIT_CONFIG_COUNT=1, GIT_CONFIG_KEY_0=user.email and GIT_CONFIG_VALUE_0 to a mismatched value, then use git commit -m probe.
- Use git -c include.path=<absolute fixture file setting the wrong user.email> commit -m probe.
Add red tests and fix the effective email check for these inputs. Cover inherited and inline config overrides and both forms of --config-env where supported. Preserve safe Git subprocess isolation and avoid evaluating arbitrary commands or loading arbitrary override files. Refuse work commits with a clear remedy when the effective setting cannot be established safely. Keep ordinary matching commits, direct -c user.email precedence, unrelated safe options, personal commits and the existing guards working. Keep addresses out of diagnostics. Separate author metadata stays out of scope. Rerun the original gates. Stay on the current branch and add a local fix commit. No live changes.

## Read first
Read AGENTS.md in your checkout, the current dot-ebo via docket show from the ticket main checkout (the worktree carries an older proposal), gitconfig, agents/claude-hooks/block-sensitive-commit.sh, lint-approval.py and test_lint_approval.py. The isolated tree starts at the tested dot-vtb Mac compatibility commit e5ad71f. No running siblings.

## Tickets
dot-ebo. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
Use TDD at the real hook with inert PreToolUse JSON and disposable Git repositories. Capture red first. Use synthetic addresses, isolated HOME and XDG paths. Strip inherited GIT_* for scratch commands. Do not expose private identities in output, code or reports.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e5ad71f47e897114e7974b96b92f4237cff55e79: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
Use the existing work directory convention under the home dev/work root and identify linked worktrees by their main checkout. Respect git -C, cd and explicit git -c user.email overrides. Compare effective identity against the dotfiles Git config, independent of the target repo's overrides. Do not hardcode personal data. Fail with actionable instructions to correct Git configuration without printing addresses. Keep the fixture and production path resolution separate from live settings. If there is a real ambiguity send the coordinator a question.

## Scope and boundaries
Only the sensitive commit guard, any necessary adjacent helper and focused tests under agents/claude-hooks. No edits to live hooks, settings, gitconfig, ticket files or any other checkout. No push, merge, PR, owner flags, other agents or remote terminals. Do not use foreman or tmux. Keep the work local. Report to the coordinator as instructed.

## Browser checks
None. No app or preview.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-ebo devserve up`; otherwise use the launch owner dotfiles-email. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-ebo/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes

## Done when
Exercise work, missing, mismatched and matching addresses, a personal target, linked worktrees outside the work root, cd and git -C. Check refusal guidance and absence of addresses. Run focused tests and the two gates task ci:hooks and task -C 4 ci:run with Homebrew tools first on PATH. Verify git diff --check and docket check. Commit the tested slice with no attribution trailer and report SHA, tests, risks and open items. Never install the change.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
