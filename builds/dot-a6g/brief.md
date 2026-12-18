# Brief: dot-a6g

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-ci on chore/dot-a6g-ci-hook-tests. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-a6g`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-a6g --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-a6g question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-a6g/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-a6g images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-a6g/report.md, not inside this worktree. Then run `hc send t16s "[dot-a6g report] ~/dev/dotfiles/builds/dot-a6g/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`task ci:run` leaves the worktree clean and runs every guard test under `agents/claude-hooks`, so publishing is not refused for stray files and GitHub's checks exercise the guards (ticket dot-a6g).

## Read first
- `docket show dot-a6g`; AGENTS.md section "Checks".
- `taskfiles/ci.yml`: the per-file hook test tasks (most start `python3 <file>` without `-B`), which of them `run` depends on, and `backup:test`.
- `.github/workflows/`: how CI calls the task and what tools the runner has (shfmt, docket, hc, Python 3.14).
- `lefthook.yml`: commit-msg runs `task ci:run`.
- The nine `agents/claude-hooks/test_*.py` files: which need shfmt, a docket binary, Herdr or the skills checkout, and how they skip today.

## Tickets
dot-a6g. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `verify-before-claiming`. This is task configuration, so the checks are commands, each shown failing before and passing after: (1) in a clean worktree, `task ci:run` then `git status --short --ignored agents scripts backup` shows no `__pycache__`; (2) a temporary failing assertion in `test_roles.py` makes `task ci:run` fail (then remove it); same for `test_stalled_go.py`; (3) with a tool missing from PATH that a test needs, the test skips with a message naming the tool instead of failing or silently passing.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 7614e612e90ac12a43e6ad528b4b7e2168d13b03: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- One discover task (`python3 -B -m unittest discover -s agents/claude-hooks`, plus `PYTHONDONTWRITEBYTECODE=1` so child interpreters the tests start do not write bytecode either) replaces the per-file list, so new test files are picked up without editing the taskfile. Keep `claude-hooks:test` (`scripts/test_claude_hooks.py`) and `backup:test`, also bytecode-free.
- Measure `task ci:run` wall time before and after on this machine. The commit-msg hook runs it on every commit. If the full suite adds more than about 20 seconds to a commit, split it: the commit hook keeps a fast task (today's set), and CI plus a named task (`task ci:hooks`) run the full discover. Report the numbers and which you chose.
- A test that cannot run on the GitHub runner must skip with a reason, never be deleted or weakened. If making a test skip requires editing a hook test file, keep the edit to the skip condition.
- Do not change what any hook does.

## Scope and boundaries
- `taskfiles/ci.yml`, the workflow file only if CI needs a tool installed or a different task name, skip conditions in hook tests if needed, AGENTS.md Checks section.
- Other builds are running: dot-rv6 edits the shell guard, `docket-owner.py` and their tests; dot-78e edits `lint-approval.py` and its test. Do not touch test bodies in those files beyond a skip decorator, and tell the coordinator if you need to.
- Do not run `task claude:hooks`, `task dot:symlink`, install or sync. Leave zsh files unformatted. Public repo: no user name, host name or home path in tracked files. Build sessions never push, so you cannot see GitHub's run: say in the report what you expect each hook test to do on the runner and why; the coordinator checks the real run on the pull request.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-a6g devserve up`; otherwise use the launch owner dotfiles-ci. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-a6g/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- The three command checks hold, with before and after output in the report.
- `task ci:run` passes in the worktree and leaves it clean; timing table included.
- The report predicts, per test file, run or skip on the GitHub runner.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
