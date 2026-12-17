# Brief: dot-zng

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/zng on feat/dot-zng-scoped-stop-hooks. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-zng`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-zng --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-zng question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-zng/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-zng images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-zng/report.md, not inside this worktree. Then run `hc send t16s "[dot-zng report] ~/dev/dotfiles/builds/dot-zng/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
At turn end, each coordinator is held only for its own initiative's work: a scoped coordinator (Herdr labels `role=coordinator` plus `scope=<epic id>`) only for stalled Go tickets, stale holds and unreported builds under that epic, and the repo coordinator only for the rest. Nobody is told to clear another initiative's queue, and work is never left with nobody held for it (ticket dot-zng).

## Read first
- `docket show dot-zng`; AGENTS.md sections "Claude Stop hook" and "Agent hooks".
- `agents/claude-hooks/coordinator.py` (`Identity(role, root, scope)`, `identity`, `holder_role`, `stop_identity`; scope landed in dot-98a), `stalled-go.py`, `recorded-asks.py` and their tests, especially the stand-in `hc` and docket used there and in `test_roles.py`.
- Read only, installed: `~/.claude/skills/dispatch/scripts/go-state.py` and `launch.py` (`coordinator_scope`, `scope_flags`). go-state.py now reads the scope itself from `hc get $HC_TERMINAL_ID` and passes `--scope` to docket; its output keys are unchanged; exit 1 means unknown.
- `docket stalled --help`: `--scope EPIC|repo`; `repo` means work without a live initiative coordinator, so docket already gives the repo coordinator a gone coordinator's tickets.
- Spec, read only: `docs/specs/epic-coordinators.md` in the docket main checkout, decision 12 and the builder check "Partition work, not capacity".

## Tickets
dot-zng. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, `principles`, then `verify-before-claiming`.
- Seam 1, `stalled-go.py` end to end with a stand-in Herdr, a stand-in docket and a stand-in go-state.py, asserting the exact argument lists each receives and the Stop decision: stalled work under epic A and epic B with both scoped coordinators live -> A's coordinator blocked only for A's ticket, B's only for B's, the repo coordinator for neither; A's coordinator gone -> the repo coordinator is blocked for A's ticket (docket's `--scope repo` answer drives this; the stand-in docket must model it); no scoped coordinator live -> the repo coordinator's calls and output are exactly as today.
- Seam 2, fingerprints: a finding notified to scope A does not suppress the same-looking or a different finding for the repo coordinator or for scope B, and an empty complete check clears only that session's state. A failed docket or go-state read logs and preserves the fingerprint as today.
- Seam 3, unchanged behaviour: the global coordinator, sessions outside Herdr (`HC_TERMINAL_ID` unset), owner-chat, builds and unknown or conflicting identity behave exactly as today; `recorded-asks.py` gives the same reminders as today for repo and scoped coordinators.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 01a64c22d9fe2aa54b6bb8877403862cbe911c03: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Scope comes only from `coordinator.py`'s identity (live `hc get` labels). Do not re-read labels a second way.
- Docket call: scoped -> `docket stalled --json --scope <epic>`. Unscoped repo coordinator -> `--scope repo` only when a live scoped coordinator holds the same checkout, otherwise no flag, matching skills' `scope_flags`. Reuse the holder read `coordinator.py` already does if it can answer that; otherwise add one role-filtered `hc ls` and treat an unreadable peer as present (fail toward `--scope repo`, which docket widens to cover gone coordinators).
- go-state.py: call it as today and keep `HC_TERMINAL_ID` in its environment; it scopes itself. Do not pass scope flags to it.
- Fingerprint state stays one file per terminal; include the scope in what is fingerprinted, so a session relabelled to another scope re-notifies.
- Failure direction: a malformed scope is already `unknown` identity (no reminders, diagnostic on stderr, as today). Never silence the repo coordinator because of a peer read failure.
- `recorded-asks.py`: keep its rule and its per-checkout open-question lookup unchanged. `docket question ls` has no scope flag; the skills coordinator suggested matching question ancestry to scope, but that is out of this ticket.
- No new registered command strings; no change to `agents/claude-hooks.json`.

## Scope and boundaries
- `agents/claude-hooks/stalled-go.py`, `coordinator.py` only if a helper belongs there, their tests, and AGENTS.md "Claude Stop hook". `recorded-asks.py` only if the identity return value forces a change; if its behaviour would change, stop and ask.
- Out of scope: the merge guard and role commands (dot-98a, done), notice routing, the merge queue, the launcher, chat-session rules.
- Do not edit the docket or skills checkouts or `~/.claude`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync. Do not start, label or message real Herdr terminals except reporting to the coordinator.
- Expected refusals of your own malformed commands or of inline scripts naming record folders need no question; write such scripts with your file tool and run them by path.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-zng devserve up`; otherwise use the launch owner zng. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-zng/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- Every case in the three seams has a test; the per-scope cases failed before the change.
- `task ci:hooks` and `task ci:run` pass in the worktree and leave it clean.
- The report shows the hook's actual Stop output for A's coordinator, B's and the repo coordinator in the two-epic case and after A's coordinator is gone; the argument lists sent to docket and go-state.py; the added Herdr calls per Stop; and what was not verified (live runs wait for real initiatives).
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
