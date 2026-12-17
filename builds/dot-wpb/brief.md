# Brief: dot-wpb

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-roles on feat/dot-wpb-role-turn-end-checks. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-wpb`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-wpb --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-wpb question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-wpb/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-wpb images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-wpb/report.md, not inside this worktree. Then run `hc send t16s "[dot-wpb report] ~/dev/dotfiles/builds/dot-wpb/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Each repo will have two sessions in its main checkout: a chat session (Herdr label `role=owner-chat`) and a coordinator loop (`role=coordinator`). The Claude Code hooks tell them apart by the live Herdr label, give each its own turn-end check, and refuse coordinator-only commands from the chat session or from a session whose identity conflicts or cannot be read (ticket dot-wpb).

## Read first
- `docket show dot-wpb`, including the 2026-12-16 note: it holds the agreed command list, refusal text and fallback rules verbatim. That note is the spec.
- AGENTS.md sections "Agent hooks", "Claude shell hook" and "Claude Stop hook".
- `agents/claude-hooks/coordinator.py` (today's `coordinator_root`: a configured main checkout qualifies even without the label), `stalled-go.py`, `recorded-asks.py`, `block-dangerous-shell.sh`, `docket-owner.py` (shfmt AST walk, `check_ambiguous`, `docket_operand`) and their tests.
- Design, read only: section 3 of `builds/sk-rep/plan.md` in the skills main checkout.
- Label contract as shipped, read only: `skills/dispatch/scripts/coordinator-start` in the skills main checkout (`existing`, `verified_terminal`, `pair_space`) and `skills/dispatch/chat.md` line 3. Coordinator: `role=coordinator`, name `<repo>`. Chat: `role=owner-chat`, name `<repo>-chat`. Same `herdr.space`. A name is not identity. A duplicate is a second live local terminal with the same role label whose cwd resolves to the same main checkout; remote addresses (containing `/`) are excluded. Build and scratch sessions carry `ticket` or `scratch` labels and are neither role.
- `hc --skill` for `hc get <address> --json` and `hc ls --label role=<role> --json` (the list omits labels; the filter is how you find holders).

## Tickets
dot-wpb. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, `principles` (state-machine-skeleton does not apply; keep identity as one pure function returning a small result), then `verify-before-claiming`.
- Seam 1, identity: one function in `coordinator.py` that returns one of: coordinator, owner-chat, global-coordinator, none (unlabelled or build/scratch), conflict, unknown, with the main checkout. Drive it in tests with a stand-in `hc` on PATH and scratch Git repos, as the existing tests do. Cases: label plus matching checkout; label with a cwd in another checkout or a linked worktree (conflict); second live local holder of the same role and checkout (conflict); remote holder ignored; ticket or scratch label wins (none); `HC_TERMINAL_ID` unset (today's checkout-only rule, unchanged); `HC_TERMINAL_ID` set but `hc get` fails, times out or finds no terminal (unknown, no folder fallback).
- Seam 2, turn end, through each hook's command line: chat with a stalled Go ticket ends unblocked; coordinator is blocked once as today; chat ending on an unrecorded question is reminded; coordinator still is; unlabelled session gets exactly today's behaviour; unknown identity prints the gap on stderr and allows the stop; global coordinator behaviour unchanged.
- Seam 3, pre-command, through the shell guard's command line: one test per entry in the coordinator-only list for a chat session (refused with the exact text) and for conflict and unknown identity; each allowed chat command (`docket new`, `note`, `question new`, reads, `hc send` to its own checkout's coordinator terminal); a real coordinator and an unlabelled session are allowed everything they are today; the listed command merely quoted in a message or ticket text is not refused.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d898e2f52ceab562ed5d64cbea243fceb7fe40af: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Everything in the ticket note is decided; do not widen or narrow the list. `closeout.py approved` is a read and allowed. `hc send`, `keys`, `kill`, `rm` are refused only when the target terminal carries a `ticket` label; if the target's labels cannot be read, refuse. `launch.py` and `closeout.py` are matched by script file name however they are invoked (`python3 <path>/launch.py prepare ...`).
- Refusal text, exact: `coordinator-only: write an instruction note on the ticket instead`.
- The existing owner-record, merge-approval, removal, push and commit checks stay on every role, unchanged and still run; the role check only adds refusals and never allows something refused today.
- No new registered command strings: do not edit `agents/claude-hooks.json` or `scripts/claude-hooks.py`. The pre-command check goes in the existing shell guard path.
- Cost: sessions with `HC_TERMINAL_ID` unset must do no Herdr calls. For labelled sessions keep it to the fewest `hc` calls that satisfy the rules, each with a short timeout (2 seconds, like the docket query), and only make the duplicate lookup when the command is on the coordinator-only list. Report the added milliseconds per command for an unlabelled build session, a coordinator, and a chat session.
- A build session (ticket label) must behave exactly as today, including when Herdr is slow: do not let this change block builds.
- Another build, dot-frv, is changing the same shell guard files right now (a check on `docket step create --run` values). Keep your additions in their own functions and avoid reformatting or reordering existing code so the two merge cleanly.

## Scope and boundaries
- `agents/claude-hooks/` code and tests; the AGENTS.md hook sections.
- pi's house-guard and the skills checkout are out of scope (skills ticket sk-4wr.3 owns them): do not edit anything under the skills checkout or `~/.claude`. Say in the report whether pi gets the pre-command check through the shared shell script.
- Do not run `task claude:hooks`, `task dot:symlink`, install or sync. Do not start, stop, relabel or message any real Herdr terminal other than reporting to the coordinator; tests use a stand-in `hc`. Real `hc get` on your own terminal is a fine read.
- Strip inherited `GIT_*` from scratch Git subprocesses. Leave zsh files unformatted. Public repo: no user name, host name or home path in tracked files. Build sessions never push.
- If a rule in the note cannot be implemented as written, or two rules collide, stop and ask the coordinator with `hc send` rather than choosing.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-wpb devserve up`; otherwise use the launch owner dotfiles-roles. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-wpb/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- Every case in the three seams has a test that failed before and passes after; the ticket's How to check holds.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree, and the worktree is clean afterwards.
- The report shows actual hook output for: a chat-labelled stand-in ending a turn with a stalled Go ticket; a chat-labelled stand-in running one coordinator-only command; an unknown-identity session at turn end and before a command. It gives the per-command cost figures, lists what was not verified (the live pair, pi), and names anything in the note you had to interpret.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
