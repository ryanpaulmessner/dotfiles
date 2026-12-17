# Brief: dot-rv6

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-pipes on feat/dot-rv6-guard-false-refusals. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-rv6`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-rv6 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-rv6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-rv6/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-rv6 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-rv6/report.md, not inside this worktree. Then run `hc send t16s "[dot-rv6 report] ~/dev/dotfiles/builds/dot-rv6/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The Claude Code shell guard stops refusing three harmless shapes (ticket dot-rv6): a read-only docket command feeding a pipe, an inline script whose visible writes are all under the session scratch folder, and message text (ticket bodies, notes, reasons) that merely mentions a command, an owner flag or a record folder. Every protection of owner records stays.

## Read first
- `docket show dot-rv6`; AGENTS.md sections "Agent hooks" and "Claude shell hook".
- `agents/claude-hooks/block-dangerous-shell.sh` lines around the two refusals `The guard could not tell where this script writes...` and `Owner action or unclear target...`, and `agents/claude-hooks/docket-owner.py` end to end (`check_ambiguous`, `docket_operand`, `check_data_path`, `inventory`, `MINIMUM`), with `test_docket_owner.py` and `test_dangerous_shell.py`.
- `docket guard paths --json` (read): the record locations and owner flags the guard protects.
- Real refused examples. Two from this coordinator: (a) `cd <scratch> && python3 - <<'EOF'` followed by a script that reads and rewrites `role-ticket.md` and writes `role-note.md` with relative names in that scratch folder, then `docket update <id> --body "$(cat <scratch>/role-ticket.md)"` (refused: could not tell where this script writes); (b) a `cat > builds/<ticket>/message-r2.md <<'EOF'` heredoc whose text named docket's hold and question folders (refused: owner action or unclear target). Three more from the docket coordinator (read-only docket output piped into an inline script) will be sent to you by the coordinator; if they have not arrived when you need them, ask with `hc send`.

## Tickets
dot-rv6. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the guard's command line (PreToolUse JSON in, exit status and message out), as the existing tests drive it, with the stand-in docket inventory they use.
- Every loosened shape gets a red-first test AND a still-refused twin in the same test: (1) `docket show X --json | python3 -c '...'` passes; `docket hold X ... | cat` and `docket close X | tee f` are treated exactly as today; a pipe whose script writes to an owner record path is refused. (2) heredoc or `-c` script after `cd <scratch>` writing relative names passes; writing an absolute scratch path passes; the same script writing under the repo's record folders, the approvals folder, docket's data folder, or to a path built from a variable the guard cannot resolve is refused. (3) an owner flag, a merge command or a record path inside `--body`, `--reason`, `--ask`, `--title`, note text or a heredoc body that is being written to an ordinary file passes; the same flag as a real argument, and the same heredoc redirected into a record path, are refused.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 7614e612e90ac12a43e6ad528b4b7e2168d13b03: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Read-only docket commands are an allowlist, not 'anything without a write verb'. Start from the non-owner read forms docket itself reports and the verbs `show`, `ls`, `ready`, `stalled`, `check`, `question show`, `question ls`, `step list`, `pull show`, `pull checkout`, `guard paths`, `doc path`, `coordinator`; list the final set in the report.
- The scratch folder is the session's own: take it from the environment the harness provides if one exists, otherwise the per-session temporary folder shape the guard can verify (resolved, real directory, under the system temporary area, not a symlink into a protected place). If you cannot identify it reliably, stop and ask rather than widening to all of `/tmp`.
- Inline scripts are judged by the destinations the guard can see (literal paths, relative names after a literal `cd`). A script that opens a computed path stays refused. This is a mistake guard, not a sandbox: do not try to interpret Python.
- Message values are data: never parse them as commands or write targets. Owner flags count only as real arguments, as today.
- Fail closed: any shape you are unsure about keeps today's refusal. No currently refused write to an owner record may become allowed; say in the report how you checked that (run the full existing suite unchanged first).
- No new registered command strings.

## Scope and boundaries
- `agents/claude-hooks/block-dangerous-shell.sh`, `docket-owner.py`, their tests, and a few lines in AGENTS.md. `block-file-write.py` only if the message-text rule lives in shared code and its behaviour does not change.
- Other builds are running: dot-78e edits `lint-approval.py`, dot-a6g edits `taskfiles/ci.yml`. Stay out of both. Keep additions in their own functions; do not reformat existing code.
- Do not edit `agents/claude-hooks.json`, `scripts/claude-hooks.py`, anything under the skills checkout or `~/.claude`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync. Never write a real owner record, approval or docket data file, even to test: use the scratch repo and separate XDG folders the tests already use.
- Leave zsh files unformatted. Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-rv6 devserve up`; otherwise use the launch owner dotfiles-pipes. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-rv6/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- The five real refused examples pass through the worktree's guard, each with its still-refused twin shown beside it in the report.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree and leave it clean (run with PYTHONDONTWRITEBYTECODE=1).
- The report lists the read-only allowlist, how the scratch folder is recognised, per-command cost change, and what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
