# Brief: dot-19j

## Standing rules
- You are a build session. Your coordinator is the session in Herdr terminal t2b. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-author on fix/dot-19j-author-email. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-19j`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-19j --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by PID. Never `pkill`, `killall` or any kill by name or pattern (`pkill -f "mix phx.server"` stops every server on the machine and other sessions' previews too).
- A feature with states (a status, a mode, a flow with steps, a draft and published pair) is built on a declared state machine: read the `principles` skill's `state-machine-skeleton` before you write state logic. Server: a transition table as data and a pure step function. Browser JavaScript: an XState v6 machine on the newest beta (`npm view xstate dist-tags.beta`). A state decided by `if`/`case` outside the machine is a review finding.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2b "[dot-19j question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-19j/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2b "[dot-19j images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-19j/report.md, not inside this worktree. Then run `hc send t2b "[dot-19j report] ~/dev/dotfiles/builds/dot-19j/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
An agent's commit in a work repository is refused when Git would record an author or committer address other than the expected work address, even if user.email is right. Matching commits and personal repositories keep working.


## Read first
AGENTS.md in this worktree and `docket show dot-19j` in the ticket main checkout. Then agents/claude-hooks/lint-approval.py (`work_email_override`, `sets_email`, `check_work_email` and the `check` function that collects environment and options), agents/claude-hooks/block-sensitive-commit.sh, and the WorkEmail class in agents/claude-hooks/test_lint_approval.py. The earlier work is in builds/dot-ebo/review-r2.md and report-r2.md in the main checkout. The base already contains it.


## Tickets
dot-19j. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
Test at the real hook with inert JSON input, extending the WorkEmail fixture. Capture each new case failing first. Use `tdd`. Never execute the commands under test. Strip inherited GIT_* variables in scratch Git subprocesses.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 2d7072f048925198c53799c88f15bb9717f4be4d: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- These currently pass with a wrong address and must be refused in a work repository: GIT_AUTHOR_EMAIL and GIT_COMMITTER_EMAIL, inline, exported or inherited; `--author` in both option forms; author.email and committer.email from checkout config, `-c`, `--config-env` and numbered Git settings; an inline HOME or XDG_CONFIG_HOME that changes which Git config is read.
- A mismatched `--author` is refused even when it credits a colleague. The owner makes such commits. Say so in the refusal.
- Amending or reusing an existing commit (`--amend`, `-C`, `-c`, `--reuse-message`) is not refused for the author already recorded in that commit. The committer address is still checked.
- Follow Git's own precedence, and confirm it against real Git in the disposable repository. Where the final address cannot be established safely, refuse with a way to fix it.
- A matching explicit address passes. Empty addresses are refused.
- Keep one refusal style. Never print an address.


## Scope and boundaries
Only agents/claude-hooks/lint-approval.py, agents/claude-hooks/block-sensitive-commit.sh if parsing needs it, agents/claude-hooks/test_lint_approval.py, and one or two lines in the Claude commit hook section of AGENTS.md. The repository is public: use synthetic addresses and no local paths.
Siblings: dotfiles-upstream (dot-4dg) has an open pull request that also edits test_lint_approval.py's Approval fixture, so leave that class alone. dotfiles-coord-path (dot-0iq) edits another part of AGENTS.md. Leave other checkouts, installed hooks, settings and Docket records alone. No install, push, PR or merge.


## Browser checks
None. No app or preview.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-19j devserve up`; otherwise use the launch owner dotfiles-author. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-19j/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- Every input listed under Decisions has a test that failed before the change and passes after it, with the hook exit code and no address in the output.
- Matching addresses, unrelated options, personal repositories and the existing secret and lint checks still pass.
- With /opt/homebrew/bin first on PATH: `python3 -B -m unittest discover -s agents/claude-hooks -p test_lint_approval.py`, then `task ci:hooks` and `task -C 4 ci:run`, then `git diff --check`. The machine is busy and guard tests have short time limits: if a test outside your change fails, rerun it alone and report both results.
- Commit the tested change locally with a conventional message containing (dot-19j) and no attribution trailer. Report the SHA, evidence, risks and remaining gaps.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
