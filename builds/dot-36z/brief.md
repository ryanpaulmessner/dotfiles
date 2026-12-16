# Brief: dot-36z

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-chainmsg on fix/dot-36z-message-text-in-chains. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-36z`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-36z --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-36z question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-36z/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-36z images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-36z/report.md, not inside this worktree. Then run `hc send t16s "[dot-36z report] ~/dev/dotfiles/builds/dot-36z/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The shell guard stops refusing a docket command whose single-quoted message text contains backticks and angle brackets when that command is part of a chain: after `cd <checkout> &&`, before a pipe, or both (ticket dot-36z). Alone as the whole command it already passes.

## Read first
- `docket show dot-36z`; AGENTS.md section "Claude shell hook".
- `agents/claude-hooks/docket-owner.py`: `message_data` (it iterates `shell_tree(source).get('Stmts')` and reads `stmt['Cmd']['Args']`, so only top-level simple commands are seen; a `BinaryCmd` from `&&`, `||` or `|` has no `Args`), the `request_data` visitor inside it (which does walk every `CallExpr`), `check` and `writes`.
- The real refused command, verbatim, read only: `/tmp/claude-1000/s/120252775622/scratchpad/refused-docket-new.txt` (between the two marker lines). Reproduce first: feed it to the worktree's `block-dangerous-shell.sh` as PreToolUse JSON; exit 2 with `Owner action or unclear target`. It passes with both the leading `cd ... &&` and the trailing pipe removed, and passes when the backticks or the `>` are removed from the body.
- `test_docket_owner.py`: the dot-rv6 message tests and their still-refused twins.

## Tickets
dot-36z. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, `diagnosing-bugs` (confirm the cause by reproduction before changing code; if the cause is not the top-level-only walk, say so and fix the real one), then `verify-before-claiming`. Seam: the guard's command line with the existing stand-in inventory. Red first, with the verbatim body (replace the home path in the `cd` with the test's scratch checkout): (1) `cd X && docket new ...`; (2) `docket new ... | python3 -c ...`; (3) both; (4) the same after `;`, inside `{ ...; }` and `( ... )`, and with `docket update --body`, `docket note <id> '...'`, `--reason`, `--ask`, `--title` in a chain. Twins that must stay refused in the same chains: the message followed by `&& docket go x --owner`; a real redirect after the message into a record folder (`... --body '...' > questions/x`); an owner flag as a real argument after the body; the body double-quoted with a live `$(docket go x --owner)` inside; a second, unmasked command in the chain that writes a record.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8b864d6dffbf8d628829d02161c3e6fee42214b0: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Widen where message values are recognised (any simple command in the statement tree: both sides of `&&`, `||`, `|`, `;`, and inside subshells and brace groups), not what counts as a message value. The value forms stay exactly as today: single-quoted, not starting with a dash, for body, reason, ask, title, the note text position and the owner-request quote.
- Do not descend into command substitutions or strings passed to `bash -c`, `eval` and similar: text there keeps today's stricter handling.
- Masking replaces only the message value's own byte span. Redirects, other arguments and other commands in the chain are still checked exactly as today.
- Prefer one walk shared with `request_data` over a second special case, if that keeps the diff small; do not restructure the function beyond what the fix needs.
- Fail closed: an unrecognised shape keeps today's refusal.

## Scope and boundaries
- `agents/claude-hooks/docket-owner.py`, `test_docket_owner.py`; one line in AGENTS.md only if a stated fact changes.
- Do not edit other hooks, `agents/claude-hooks.json`, the docket or skills checkouts or `~/.claude`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync. Never run the inspected docket commands for real.
- The untracked `.pi/jev-lens.log` in the worktree is the harness's: leave it. A refusal of your own malformed command, or of an inline script that names record folders, is expected: write such scripts with your file tool and run them by path. Ask only if a well-formed ordinary command is refused.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-36z devserve up`; otherwise use the launch owner dotfiles-chainmsg. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-36z/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- The verbatim command passes through the worktree's guard in all three chained forms and every twin is refused; output for each shown in the report.
- `task ci:hooks` and `task ci:run` pass in the worktree and leave it clean.
- The report states the confirmed cause in one sentence, the per-command cost change, and what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
