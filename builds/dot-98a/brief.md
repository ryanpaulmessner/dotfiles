# Brief: dot-98a

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-scope on feat/dot-98a-scoped-coordinators. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-98a`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-98a --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-98a question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-98a/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-98a images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-98a/report.md, not inside this worktree. Then run `hc send t16s "[dot-98a report] ~/dev/dotfiles/builds/dot-98a/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator scoped to one initiative (Herdr labels `role=coordinator` plus `scope=<epic id>`) is refused `gh pr merge`; only the repo coordinator merges. And scope becomes part of identity, so a scoped coordinator and the repo coordinator in the same main checkout are not a duplicate: today the guards would call that a conflict and lock both out of coordinator-only commands (ticket dot-98a).

## Read first
- `docket show dot-98a`; AGENTS.md sections "Agent hooks", "Claude shell hook" and "Claude Stop hook".
- Spec, read only: `docs/specs/epic-coordinators.md` in the docket main checkout, decisions 9, 17 and 23 and the builder check bullets "Scope is part of identity" and "Coverage is not merge authority".
- `agents/claude-hooks/coordinator.py` (`identity`, `holder_role`: today any second live local `role=coordinator` holder at the same checkout makes `conflict`), `role_commands.py` (coordinator-only list; `gh pr merge` is on it and refused for conflict and unknown), `merge-approval.py` (`checker`, `target`, `refuse`), `block-dangerous-shell.sh` (where `merge` and `role_check` are created) and their tests, especially `test_roles.py` and `test_merge_approval.py`.
- `hc --skill` for `hc get` and `hc ls --label` output.

## Tickets
dot-98a. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, `principles`, then `verify-before-claiming`. Seam 1, identity, with the stand-in `hc` from `test_roles.py`: repo coordinator alone -> coordinator; repo coordinator plus a live `scope=A` coordinator in the same checkout -> each is coordinator (repo and scope A), neither conflict; two live `scope=A` -> conflict for both; `scope=A` plus `scope=B` -> both fine; empty scope value, scope with whitespace or path characters, or a non-string -> unknown; remote and finished holders ignored as today; a `scope` label on a build (ticket label) changes nothing for it.
- Seam 2, the shell guard's command line: `gh pr merge` (every form the merge guard already recognises: number, URL, `--repo`, inside `bash -c`, after `&&`) from a scoped coordinator is refused with the new message before any approval lookup; from the repo coordinator it behaves exactly as today (allowed with a recorded approval at the pin, refused without); from the global coordinator and from a session outside Herdr exactly as today; from a session with `HC_TERMINAL_ID` set whose labels cannot be read, refused. Seam 3: with a scoped coordinator live, the repo coordinator can still run each coordinator-only command; the scoped coordinator can run every coordinator-only command except merge (it launches, publishes and retires its own builds per the spec).
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 6cba8361cd44b608eac91d96552a7c45cdfa9018: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Scope is read only from the session's own live `hc get` labels; never from the folder, the branch or the ticket. No `scope` label means the repo coordinator. A malformed scope never grants repo authority: treat as unknown. Valid scope: a non-empty docket ticket id shape (letters, digits, `-` and `.`); anything else is malformed.
- Duplicate rule: conflict only between live local holders with the same role, the same checkout and the same scope (absent scope counts as its own value 'repo'). Use the existing role-filtered `hc ls` and read each holder's labels; if a holder's labels cannot be read, treat as conflict as today's code would.
- Refusal text for a scoped merge, exact: `Only the repo coordinator merges. Hand the approved pull request to it with a docket note.`
- The refusal does not depend on approval state and runs before any network or docket call. Do not change the approval check, the pin rule or the global coordinator's behaviour (the spec enforces decision 23 in the global instructions, not here).
- Identity stays one cached snapshot per shell invocation. Ordinary commands that are not on the coordinator-only list make no new Herdr calls.
- No new registered command strings.

## Scope and boundaries
- `agents/claude-hooks/coordinator.py`, `role_commands.py`, `merge-approval.py` only if the refusal belongs there, their tests, and AGENTS.md.
- Out of scope: turn-end per-scope queues (dot-zng), notice routing, the merge queue, the launcher. Do not change `stalled-go.py` or `recorded-asks.py` beyond what the identity return value forces; if their behaviour would change, stop and ask.
- Do not edit the docket or skills checkouts or `~/.claude`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync. Never run `gh pr merge` or any approval command for real; tests feed the guard inert JSON. Do not start, label or message real Herdr terminals except reporting to the coordinator.
- The untracked `.pi/jev-lens.log` is the harness's: leave it. Expected refusals of your own malformed commands or of inline scripts naming record folders need no question; write such scripts with your file tool and run them by path.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-98a devserve up`; otherwise use the launch owner dotfiles-scope. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-98a/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- Every case in the three seams has a test; the new refusal and the no-conflict cases failed before the change.
- `task ci:hooks` and `task ci:run` pass in the worktree and leave it clean.
- The report shows the guard's actual output for a scoped coordinator's merge, a repo coordinator's merge without approval (unchanged message), and the identity of both coordinators side by side; states the added cost per merge; lists what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
