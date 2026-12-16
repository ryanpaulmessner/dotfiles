# Brief: dot-w0n

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-wake on fix/dot-w0n-stop-hook-go-state-import. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-w0n`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-w0n --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-w0n question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-w0n/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-w0n images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-w0n/report.md, not inside this worktree. Then run `hc send t16s "[dot-w0n report] ~/dev/dotfiles/builds/dot-w0n/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The stalled-go Stop hook's stale-hold and unread-report checks work again against the real skills wake-up script, and a test runs that real script so a break like this cannot pass silently (ticket dot-w0n).

## Read first
- `docket show dot-w0n`; AGENTS.md section "Claude Stop hook".
- `agents/claude-hooks/stalled-go.py`, function `go_state`: it runs `[sys.executable, '-I', script]`. `-I` implies `-P`, which removes the script's folder from the import path.
- `~/.claude/skills/dispatch/scripts/go-state.py` (read only; it is a link into the skills checkout): it does `import house_toml` from its own folder. Reproduce from the dotfiles main checkout by running it with `python3 -I`: ModuleNotFoundError.
- `agents/claude-hooks/test_stalled_go.py`: uses a stand-in go-state under a scratch HOME.

## Tickets
dot-w0n. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam 1 (red first): a test that starts the real installed wake-up script exactly the way the hook's `go_state` starts it, in a scratch docket-free directory or a scratch repo, and asserts it does not die on import (valid JSON, or one of its documented exit statuses 0, 3, 4, or a clean exit 1 with its own message; an ImportError or ModuleNotFoundError traceback fails the test). Resolve the script through the same path the hook uses with the real HOME; skip with a clear message when the skills checkout is absent (CI has none). Seam 2: the existing stand-in tests, extended so the stand-in imports a sibling module from its own folder, which fails today and passes after.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against a143bf391c0d9fc8fb9cc8eeca1d0fd8ad94f9d6: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Fix in dotfiles, not in the skills script.
- Keep as much isolation as the call can have: the script's own folder must be importable, but do not let the caller's environment (PYTHON* variables, user site, current directory) leak in. `-E -s` without `-P`, or `-I` plus an explicit path for the script's folder, are both acceptable; choose the one that is simplest and say why. Note that without `-P` Python puts the script's folder first on the path, which is the skills checkout the hook already trusts.
- A failing check must stay non-blocking with a one-line stderr message, as today.
- No new registered command strings; stay inside the 15 second timeout.

## Scope and boundaries
- `agents/claude-hooks/stalled-go.py` and `test_stalled_go.py` only; the AGENTS.md Stop hook paragraph only if a stated fact changes.
- Do not edit anything under the skills checkout or `~/.claude`. Do not touch other hooks, `agents/claude-hooks.json` or `scripts/claude-hooks.py`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync.
- Do not take on the spawn-cost note on the ticket.
- Tests that use the real HOME may only read; all writes go to scratch directories. Strip inherited `GIT_*` from scratch Git subprocesses.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-w0n devserve up`; otherwise use the launch owner dotfiles-wake. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-w0n/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- The ticket's How to check holds: the new real-script test fails on the starting commit and passes after; the stand-in sibling-import test likewise.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree; say whether the real-script test ran or was skipped in each.
- The report shows the hook's actual output for a coordinator Stop in a scratch repo with a stale hold or unread report present, using the real script if you can stage it, and says what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
