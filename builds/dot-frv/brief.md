# Brief: dot-frv

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-frv on feat/dot-frv-short-remote-step-commands. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-frv`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-frv --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-frv question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-frv/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-frv images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-frv/report.md, not inside this worktree. Then run `hc send t16s "[dot-frv report] ~/dev/dotfiles/builds/dot-frv/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The Claude Code shell guard refuses a docket step for another machine whose command the owner would have to type is long or chained, with the message `Use one short tracked command on that machine, or ticket it first.` (ticket dot-frv). The owner has no clipboard between machines.

## Read first
- `docket show dot-frv`; AGENTS.md sections "Agent hooks" and "Claude shell hook".
- `agents/claude-hooks/block-dangerous-shell.sh` and `docket-owner.py`: how the guard already walks the shfmt AST and recognises real docket invocations (`check_ambiguous`, `docket_operand`), and how quoted text is treated as data.
- `docket step create --help` for the flags (`--machine NAME`, repeated `--action ... --run COMMAND --expect ...`; value options also accept `--name=value`).
- `~/.claude/skills/tickets/scripts/ask.py` (read only): its `step` subcommand and how it spells the machine and run flags.
- Fixtures and the requested check: `builds/sk-7gq/report.md` in the skills main checkout (read only), lines around `check:` / `blocks:` / `passes:`.

## Tickets
dot-frv. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the guard's command-line entry, as the existing `test_dangerous_shell.py` drives it (PreToolUse JSON in, exit status and message out). Red first for each: (1) the verbatim blocked command from the skills report is refused with the exact message; (2) the passing example from the ticket is allowed; (3) a 150-character plain run value with a machine flag is refused (length alone); (4) short run values containing `&&`, `|` and `;` are each refused (one test per operator); (5) the same long chained run without a machine flag is allowed; (6) `--machine=NAME` and `--run=COMMAND` forms, and flags in any order, behave the same; (7) a step with several actions is refused when any one run value fails; (8) the same invocations through `ask.py step` (called by path with `python3`); (9) the command text merely quoted inside another command (an echo, a ticket note) is not refused.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d898e2f52ceab562ed5d64cbea243fceb7fe40af: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The check lives in the existing shell guard path, not a new registered script: no new command strings in `agents/claude-hooks.json`. If you find a strong reason this cannot work, stop and ask.
- Limits: a run value longer than 60 characters, or containing `&&`, `|` or `;` anywhere in the value, is refused. Exactly 60 characters passes. Do not try to parse the run value as shell; a literal substring test is the rule.
- Applies only when a machine flag is present on a real `docket step create` or `ask.py step` invocation. The legacy `--copy` value is out of scope.
- Read argument values from the parsed AST words (after quote removal), not by regex over the raw line. If a run or machine value is not a literal (contains an expansion or substitution), refuse with the same message: the guard cannot measure it.
- The existing owner-record, merge and removal checks keep their behaviour and order; this check must not turn a currently refused command into an allowed one.
- Fail closed like the rest of the guard.

## Scope and boundaries
- `agents/claude-hooks/` guard code and its tests; one or two lines in the AGENTS.md "Claude shell hook" section.
- Do not edit anything under the skills checkout or `~/.claude`. Do not touch `agents/claude-hooks.json` or `scripts/claude-hooks.py`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync. pi's guard is out of scope: say in the report whether pi gets this check through the shared shell script or not.
- Do not create real steps: every test drives the guard only, and never runs the docket command it inspects.
- Leave zsh files unformatted. Public repo: no user name, host name or home path in tracked files (the blocked fixture contains `~/dev/...` paths, which are fine; no absolute home path). Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-frv devserve up`; otherwise use the launch owner dotfiles-frv. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-frv/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- Every case in the seam list has a test that failed before the change and passes after.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree, and the worktree is clean afterwards (no `__pycache__` left behind).
- The report shows the guard's actual output for the blocked and the passing fixture, the added per-command cost in milliseconds, and what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
