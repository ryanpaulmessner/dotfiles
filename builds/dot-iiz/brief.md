# Brief: dot-iiz

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/iiz on fix/dot-iiz-zshenv-local-bin. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-iiz`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-iiz --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-iiz question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-iiz/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-iiz images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-iiz/report.md, not inside this worktree. Then run `hc send t16s "[dot-iiz report] ~/dev/dotfiles/builds/dot-iiz/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Every zsh on both machines, including non-interactive commands run over SSH, finds `~/.local/bin` (where `hc` lives), so docket on the Mac stops reporting Herdr offline. Interactive PATH order on both machines stays exactly as today (ticket dot-iiz).

## Read first
- `docket show dot-iiz` (the coordinator's findings are in Why now); AGENTS.md "These files are live" and the "Leave zsh files unformatted" rule.
- `zshenv` (helpers `path_prepend`/`path_append`, Omarchy env-bootstrap, cargo append, `.zshenv.local`) and `zshrc` around line 45 (`path_prepend "$HOME/.local/bin"`).
- On the desktop, Omarchy's env-bootstrap already puts `~/.local/bin` on PATH, so zshrc's prepend is a no-op there today. On the Mac only zshrc adds it, at the front of interactive PATH.

## Tickets
dot-iiz. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `verify-before-claiming`. No unit-test harness for zsh startup: verify with scripted before/after comparisons in temporary HOMEs. For each case run the old and new files: `env -i HOME=<tmp> zsh -c 'print -r -- $PATH'` (non-interactive), `env -i HOME=<tmp> zsh -ic 'print -r -- $PATH'` (interactive), and the same with a starting PATH that lacks Omarchy's env-bootstrap to model the Mac (e.g. run with the bootstrap path unreadable, or a copy of zshenv with that line neutralised in the scratch copy only). Expected: non-interactive gains `~/.local/bin` exactly once; interactive PATH identical to before, on both the Omarchy and Mac-like case.
- Also check a nested case: interactive zsh started from a non-interactive zsh environment (`zsh -c 'zsh -ic ...'`), and say plainly whether its order differs from today.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against fcb53d15e2c80988a207b3016c6417fbced3d824: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The fix lives in `zshenv` (SSH runs remote commands through the login shell, zsh, which always reads `~/.zshenv`). No sshd, Herdr or `.local` file changes.
- Coordinator's recommended shape, adopt unless the checks show a problem: in `zshenv`, add `~/.local/bin` only for non-interactive shells, e.g. `[[ -o interactive ]] || path_append "$HOME/.local/bin"`, leaving interactive startup to zshrc exactly as today. If you find a cleaner idempotent way that keeps interactive order identical on both platforms, explain why in the report.
- Use the existing helpers; never duplicate the entry. Leave zsh files unformatted (no shfmt, no dprint on them).

## Scope and boundaries
- `zshenv`, `zshrc` only if unavoidable, and one AGENTS.md sentence if it helps a reader.
- Do not edit real `~/.zshenv`, `~/.zshrc` or anything in `~`; test with temporary HOME directories and copies of the files. Do not run `task dot:symlink`, install or sync. Do not touch the Mac; the coordinator checks it after merge.
- After the change, `zsh -ic 'echo ok'` from the worktree copy (temporary HOME linking the worktree files) starts cleanly.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-iiz devserve up`; otherwise use the launch owner iiz. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-iiz/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- The before/after PATH comparisons for all cases are in the report with actual output (home path replaced by `~`).
- `task ci:run` and `task ci:hooks` pass in the worktree and leave it clean.
- Work committed on the branch in a conventional commit; report path sent to the coordinator with `hc send`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
