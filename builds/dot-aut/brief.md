# Brief: dot-aut

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-quiet on fix/dot-aut-stop-hook-repeats-for-routed-repos. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-aut`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-aut --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-aut question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-aut/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-aut images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-aut/report.md, not inside this worktree. Then run `hc send t16s "[dot-aut report] ~/dev/dotfiles/builds/dot-aut/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The global coordinator is blocked by the stalled-go Stop hook once per distinct set of findings in repos routed to it, then can end its turns until that set changes (ticket dot-aut). Repo coordinators are blocked exactly as today.

## Read first
- `docket show dot-aut`; AGENTS.md section "Claude Stop hook".
- `agents/claude-hooks/stalled-go.py` (the `global_session` path in `main`: `fallback_roots`, the three sections, and the 'Notify the owner once' line), `coordinator.py`, `test_stalled_go.py`.
- `agents/claude-hooks/hook-python.sh`: Stop entries run through it with `--stop`; nothing to change there.

## Tickets
dot-aut. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the hook run as a subprocess with Stop JSON on stdin, as `test_stalled_go.py` already does, with fake `docket`, `hc` and go-state and a scratch state directory. Red first: a global session with the same stalled tickets in a routed repo is blocked on the first stop and must pass on the second (today it blocks again). Then: a changed set (ticket added, or a different stale hold or unreported report) blocks once more; a set that empties and later returns blocks again; a repo coordinator with the same findings is blocked on every stop; an unwritable or corrupt state file does not crash the hook or block forever.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d5a98a4edd912e8559f3305577a5d94f753f5f02: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Only the global session's behaviour changes. A repo coordinator can act on its findings, so it stays blocked each turn.
- Remember what was already reported as a fingerprint of the full finding set (stalled ticket ids, stale holds and unreported reports, with their repo), keyed by the coordinator's terminal. Block when the current set differs from the remembered one; when the set is empty, clear the memory.
- Keep the memory in a small file under the XDG state directory (`$XDG_STATE_HOME`, default `~/.local/state`), never in a repo and never under any docket approvals folder. Write it atomically. If it cannot be read or written, prefer blocking again over silently staying quiet, but never raise.
- A probe that fails or times out must not overwrite the remembered set with a partial one.
- Keep the wording of the notice; you may add one short line saying it will not repeat until the list changes.
- Stay within the hook's 15 second registration timeout; no new registered command strings.

## Scope and boundaries
- `agents/claude-hooks/stalled-go.py`, `test_stalled_go.py`, and the "Claude Stop hook" paragraph of AGENTS.md. `coordinator.py` only if the change truly belongs there.
- Do not touch the other hooks, `agents/claude-hooks.json`, `scripts/claude-hooks.py`, docket, the skills repo or `~/.claude/settings.json`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync.
- Tests use scratch HOME and XDG directories only; never write the real state directory. Strip inherited `GIT_*` from scratch Git subprocesses.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-aut devserve up`; otherwise use the launch owner dotfiles-quiet. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-aut/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- The ticket's How to check holds, shown by tests named for each case above.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree.
- The report shows the hook's actual output on a first and a second stop for a global session and for a repo coordinator, names the state file's location, and says what was not verified (the live global coordinator).
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
