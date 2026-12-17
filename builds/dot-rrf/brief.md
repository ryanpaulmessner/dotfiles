# Brief: dot-rrf

## Standing rules
- You are a build session. Your coordinator is the session in Herdr terminal t2b. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-local-checks on chore/dot-rrf-local-checks. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-rrf`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-rrf --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by PID. Never `pkill`, `killall` or any kill by name or pattern (`pkill -f "mix phx.server"` stops every server on the machine and other sessions' previews too).
- A feature with states (a status, a mode, a flow with steps, a draft and published pair) is built on a declared state machine: read the `principles` skill's `state-machine-skeleton` before you write state logic. Server: a transition table as data and a pure step function. Browser JavaScript: an XState v6 machine on the newest beta (`npm view xstate dist-tags.beta`). A state decided by `if`/`case` outside the machine is a review finding.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2b "[dot-rrf question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-rrf/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2b "[dot-rrf images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-rrf/report.md, not inside this worktree. Then run `hc send t2b "[dot-rrf report] ~/dev/dotfiles/builds/dot-rrf/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Pull requests in this repo no longer start GitHub CI. Every check CI ran has a working local equivalent that runs before a commit or push, and CI can still be started by hand.


## Read first
AGENTS.md in this worktree (Checks, Git hooks and Claude commit hook sections) and `docket show dot-rrf` in the ticket main checkout. Then .github/workflows/ci.yml, lefthook.yml, taskfiles/ci.yml and the `doctor` task in Taskfile.dist.yml.


## Tickets
dot-rrf. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
No `tdd`: this is configuration. Prove each local check by planting one fault, seeing a nonzero exit, then removing it. Plant faults only in this worktree or a disposable clone, and never commit them. Use `writing-for-agents` for the AGENTS.md edit.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 2d7072f048925198c53799c88f15bb9717f4be4d: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- ci.yml keeps all its jobs. Remove the `push` and `pull_request` triggers and keep only `workflow_dispatch`.
- Keep commit checks fast: `task ci:run` takes about 90 seconds now, so do not add slow work to it. Put the full set (all former CI jobs, including `ci:hooks` and the gitleaks history scan) behind one task run by a lefthook pre-push job. Reuse existing tasks instead of copying commands.
- Keep the same rules, ignore lists and paths as CI. If a local tool version reports something CI did not, report it. Do not loosen a rule or reformat unrelated files.
- Two CI steps end in `|| true` (Brewfile and Lua diagnostics) and can never fail. Make the local versions fail on a real syntax error without requiring every Brewfile package to be installed. Say in the report what each now detects.
- editorconfig-checker is not installed on this Mac. Find how the repo normally provides tools (.tool-versions, Brewfile, uvx) and follow that. A missing tool must fail with a message naming it, never skip silently. Do not install system packages: report what the owner must install.
- Must work on macOS and Omarchy. The macOS-only Brewfile check may say it is skipped on Linux.
- The hooks run inside Git, so strip inherited GIT_* variables where a test creates scratch repositories.


## Scope and boundaries
.github/workflows/ci.yml, lefthook.yml, taskfiles/ci.yml, Taskfile.dist.yml only if needed, tool pins if needed, and the AGENTS.md and README lines that describe checks or CI. The repository is public: no local paths or machine details.
Siblings: dotfiles-upstream (dot-4dg) has an open pull request touching AGENTS.md and the guards. dotfiles-coord-path (dot-0iq) edits `doctor` in Taskfile.dist.yml and another part of AGENTS.md. dotfiles-author (dot-19j) edits lint-approval.py and the Claude commit hook section. Keep edits small and away from theirs.
Do not run `lefthook install`: linked worktrees share the main checkout's hooks. Use `lefthook run pre-push` to test. No push, PR, merge, GitHub settings change or manual CI run. Leave Docket records alone.


## Browser checks
None. No app or preview.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-rrf devserve up`; otherwise use the launch owner dotfiles-local-checks. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-rrf/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- ci.yml has only the `workflow_dispatch` trigger and is valid YAML.
- The report has a table: each former CI job, its local command, when it runs, and the planted fault that made it fail. A planted spelling error fails.
- The full task passes on the clean tree with /opt/homebrew/bin first on PATH, with its total time. Note what that adds to each push.
- `task ci:run`, `task ci:hooks` and `git diff --check` pass. The machine is busy and guard tests have short time limits: rerun an unrelated failure alone and report both results.
- The commit hook will refuse ci.yml until the owner accepts a fingerprint. That is expected. Stage only ci.yml for its own commit and commit everything else first. Then send the coordinator the exact refusal, including the printed command and fingerprint, and stop there with ci.yml staged and unchanged. Never edit it afterwards, bypass the hook, file the question yourself or pass an owner flag.
- Commits use conventional messages containing (dot-rrf) and no attribution trailer. Report SHAs, evidence, risks and remaining gaps.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
