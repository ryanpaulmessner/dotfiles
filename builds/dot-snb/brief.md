# Brief: dot-snb

## Standing rules
- You are a build session. Your coordinator is the session in Herdr terminal t2b. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-git-rules on fix/dot-snb-git-rules. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-snb`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-snb --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by PID. Never `pkill`, `killall` or any kill by name or pattern (`pkill -f "mix phx.server"` stops every server on the machine and other sessions' previews too).
- A feature with states (a status, a mode, a flow with steps, a draft and published pair) is built on a declared state machine: read the `principles` skill's `state-machine-skeleton` before you write state logic. Server: a transition table as data and a pure step function. Browser JavaScript: an XState v6 machine on the newest beta (`npm view xstate dist-tags.beta`). A state decided by `if`/`case` outside the machine is a review finding.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2b "[dot-snb question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-snb/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2b "[dot-snb images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-snb/report.md, not inside this worktree. Then run `hc send t2b "[dot-snb report] ~/dev/dotfiles/builds/dot-snb/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The shell guard's four remaining Git rules (hard reset, forced clean, forced branch delete, broad checkout or restore) refuse only commands that actually run. Quoted text that names one of them (a commit message, an `hc send` message, a docket note) is no longer refused. Every real command these rules refuse today is still refused.


## Read first
AGENTS.md in this worktree (Claude shell hook section) and `docket show dot-snb` in the ticket main checkout. Then agents/claude-hooks/block-dangerous-shell.sh: the four grep rules near lines 50-60, the earlier push rule and its fallback, and the Python shfmt walker below (`check`, `check_push`, `git_subcommand`, `check_push_fallback`, the strict computed-name check). dot-585 (commits 96c984d and eea7534 on master) moved the push rule into the walker the same way; follow that shape. Tests: test_dangerous_shell.py.


## Tickets
dot-snb. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
Test at the real hook with inert PreToolUse JSON on stdin and disposable repos, extending test_dangerous_shell.py. Capture each new case failing first. Use `tdd`.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 4ce987075fb3c0361f2af3a644c617929c5d3396: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Decide each of the four rules in the shfmt walker, so only executed words count and quoted data does not. Keep exactly what each rule refuses today and the same refusal texts.
- Every form refused today stays refused, including through `env`, `nice`, `command`, `timeout`, an absolute git path, `sh -c`, `bash -c`, `eval`, `xargs`, after `&&`, `;` or `|`, with `git -C <path>`, and with a computed command name. If the walker cannot resolve the words (expansions, unparseable input), refuse.
- If the walker cannot run (shfmt missing or failing), keep today's behaviour: the grep rules refuse, as the push rule's fallback does.
- Scope is these four rules. Leave the push rule, the removal check and the other guards as they are.


## Scope and boundaries
agents/claude-hooks/block-dangerous-shell.sh, its tests, and the Claude shell hook section of AGENTS.md if the description changes. The repository is public: made-up names only. Leave link_guard.py, merge-approval.py, role_commands.py, docket-owner.py, recorded-asks.py, stalled-go.py, live settings and ~/.claude/hooks alone. Never run any of the four commands against a real checkout; probe only in disposable repos.
Your commit message describes these rules: write them in plain words and never put the Git command name next to the subcommand and its force flag, or the current guard refuses the commit.
No install, push, PR or merge.


## Browser checks
None. No app or preview.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-snb devserve up`; otherwise use the launch owner dotfiles-git-rules. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-snb/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- Tests that failed first: for each of the four rules, a commit whose `-m` message names the command is allowed, a quoted `hc send` message naming it is allowed, and a docket note naming it is allowed.
- Tests that pass before and after: each refused form listed above for all four rules, safe neighbours (`git reset --soft`, `git clean -n`, `git branch -d`, `git checkout <branch>`) allowed, and the shfmt-missing fallback.
- With /opt/homebrew/bin first on PATH: the focused test file, `task ci:hooks`, `task -C 4 ci:run` and `git diff --check` pass. The machine can be busy and guard tests have short time limits: rerun an unrelated failure alone and report both results. Run tests with `python3 -B`.
- Commit locally with a conventional message containing (dot-snb) and no attribution trailer. Report the SHA, evidence, risks and remaining gaps.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
