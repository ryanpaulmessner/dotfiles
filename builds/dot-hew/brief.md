# Brief: dot-hew

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-ownerreq on feat/dot-hew-owner-request-chat-only. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-hew`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-hew --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-hew question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-hew/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-hew images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-hew/report.md, not inside this worktree. Then run `hc send t16s "[dot-hew report] ~/dev/dotfiles/builds/dot-hew/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Docket is adding `docket new ... --owner-request 'the owner's words'`, which files a ticket that starts approved. Docket does not check who runs it. The shell guard must allow that flag only for a live `role=owner-chat` session in its own main checkout and refuse it for every other session (ticket dot-hew). Today the live guard lets it through for anyone.

## Read first
- `docket show dot-hew`; AGENTS.md sections "Agent hooks" and "Claude shell hook".
- `agents/claude-hooks/coordinator.py` (`identity(cwd)` returns one of coordinator, owner-chat, global-coordinator, none, conflict, unknown), `role_commands.py` (how the shell walk calls a checker with parsed executable words, one identity snapshot per invocation), and `block-dangerous-shell.sh` (where `role_check` is created: only when `HC_TERMINAL_ID` is set and a cheap text filter matches).
- `agents/claude-hooks/docket-owner.py`: how owner flags from `docket guard paths --json` are refused on real docket invocations and how quoted message text is treated as data (`message_data`).
- Docket's spec, read only: `builds/docket-79v.2/spec.md` in the docket main checkout.
- `test_roles.py` for the stand-in `hc` fixture and role sessions.

## Tickets
dot-hew. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the guard's command line (PreToolUse JSON in, exit status and message out) with the stand-in Herdr from `test_roles.py`. Red first, the flag REFUSED for: a coordinator in its main checkout; the global coordinator; a build (ticket label); a scratch-labelled session; a live session with no role label; `HC_TERMINAL_ID` unset (even in a configured main checkout); an owner-chat session whose hook cwd is another checkout or a linked worktree (conflict); a duplicate owner-chat holder (conflict); `hc get` failing or timing out (unknown). ALLOWED: an owner-chat session in its own main checkout. Forms, each tested: `--owner-request 'text'`, `--owner-request='text'`, the flag before or after the title, on `docket new` and on any other docket subcommand (refused there for non-chat; for chat, pass it through and let docket refuse), through `command docket`, `env ... docket`, a path to the docket binary, `bash -c "docket new ... --owner-request ..."`, inside `$(...)`, and after `&&` or `;`. Data, always allowed: the flag text inside a single-quoted note, body, reason or heredoc body. Unchanged: `--owner` and the other owner flags are still refused for the owner-chat session.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against b21502faebe4d900b985f63f4cac82981b75d58a: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Fail closed: anything other than identity exactly `owner-chat` (with a main checkout) is refused. This differs from the coordinator-only list in one way that matters: with `HC_TERMINAL_ID` unset the flag is REFUSED, so the check cannot live behind the existing `'HC_TERMINAL_ID' in os.environ` condition. A session outside Herdr gets no Herdr call and a refusal.
- Match the flag as an argument of a real docket invocation found by the shell walk, by exact name `--owner-request` or prefix `--owner-request=`. Also refuse when the command text contains the flag and the guard cannot parse the command. Do not rely on docket's `guard paths` inventory for this flag: it is not listed there and no key may be added.
- If a word that could be the flag is not a literal (expansion, substitution, variable holding flags, `"$@"`, `xargs docket`), refuse when the raw command text contains `owner-request` anywhere outside single-quoted message values; otherwise leave today's behaviour.
- Refusal text, exact: `Only the owner's chat session can file an owner request. File the ticket normally with docket new.`
- No new registered command strings. Cost for commands that do not mention the flag: zero added work beyond one substring test.
- The quoted request text itself (the value after the flag) is data: do not parse it as a command, and a value that mentions `--owner` or a record folder must not trip other checks for the chat session.

## Scope and boundaries
- `agents/claude-hooks/` guard code and tests; a few lines in the AGENTS.md shell hook section. Put the new check in its own function or small module; do not reformat existing code.
- Do not edit `agents/claude-hooks.json`, `scripts/claude-hooks.py`, the docket checkout, the skills checkout or `~/.claude`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync.
- Never run a real `docket new --owner-request`, with any binary, anywhere: the installed docket may or may not have the flag yet and a real run could create approved work. Tests feed the guard inert JSON only.
- Do not start, relabel or message real Herdr terminals except reporting to the coordinator.
- Leave zsh files unformatted. Public repo: no user name, host name or home path in tracked files. Build sessions never push.
- If a rule here cannot be implemented as written, stop and ask the coordinator with `hc send`.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-hew devserve up`; otherwise use the launch owner dotfiles-ownerreq. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-hew/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- Every case in the seam list has a test; each refusal case failed (was allowed) before the change.
- `task ci:hooks` and `task ci:run` pass in the worktree and leave it clean.
- The report shows the guard's actual output for a coordinator, a build and an owner-chat stand-in, lists every wrapper form tested and any form you could not close, says whether pi gets the check through the shared shell script, gives the per-command cost, and lists what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
