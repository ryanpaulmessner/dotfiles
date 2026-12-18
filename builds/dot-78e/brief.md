# Brief: dot-78e

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-lintscope on feat/dot-78e-narrow-lint-approval. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-78e`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-78e --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-78e question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-78e/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-78e images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-78e/report.md, not inside this worktree. Then run `hc send t16s "[dot-78e report] ~/dev/dotfiles/builds/dot-78e/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
In the docket repo, the commit guard asks for the owner's lint approval only for the files that set the quality bar, not for every file under `scripts/` (ticket dot-78e).

## Read first
- `docket show dot-78e`, including the 2026-12-16 note with the protected list agreed with the docket coordinator. That note is the spec.
- AGENTS.md section "Claude commit hook".
- `agents/claude-hooks/lint-approval.py` (`TREES = ('.cargo/', 'guard/', 'scripts/', '.github/workflows/')`, `protected`, the fingerprint and question text) and `test_lint_approval.py`; `block-sensitive-commit.sh` for how it is called.
- Read only, for the real layout: the docket main checkout at `~/dev/utils/docket` (`scripts/gate.sh`, `scripts/lint_floor.py`, `scripts/guard-text.sh`, `scripts/guard_text.py`, `guard/`, `deny.toml`, `Cargo.toml`, `.github/workflows/`).

## Tickets
dot-78e. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the commit guard's command line as `test_lint_approval.py` drives it, against scratch Git repos shaped like docket. Red first: a commit adding `scripts/mac/setup.sh` passes with no question; a commit changing any other unlisted file under `scripts/` passes. Still refused until the fingerprint is accepted (existing or new tests): `scripts/gate.sh`, `scripts/lint_floor.py`, `scripts/guard-text.sh`, `scripts/guard_text.py`, a file under `guard/`, `deny.toml`, `clippy.toml`, `rustfmt.toml`, a `[lints]` or `[workspace.lints]` table, a workflow file, a file under `.cargo/`. Cover add, modify, delete and rename (a rename of `scripts/gate.sh` away, or of another file onto it, is a protected change), and the `-a`, path and preceding `git add` forms the hook already handles.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 7614e612e90ac12a43e6ad528b4b7e2168d13b03: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Protected set, exact: the four named scripts; everything under `guard/`, `.cargo/` and `.github/workflows/`; root-level `deny.toml`, `clippy.toml`, `rustfmt.toml` (also the dotted forms `.clippy.toml` and `.rustfmt.toml`, which cargo reads); the lint tables and profile overflow checks in every `Cargo.toml` as today. Everything else under `scripts/` is unprotected.
- `deny.toml`, `clippy.toml` and `rustfmt.toml` are additions to today's set. Say so in AGENTS.md and the report.
- Byte-equality rules, fingerprinting, question wording and the refusal flow do not change. The fingerprint of an unchanged protected set should not change for files that were and stay protected; if narrowing changes existing fingerprints, say so in the report, because an accepted answer in docket would stop matching.
- The set is docket's; this hook only acts in the docket repo as today. Do not make it configurable.

## Scope and boundaries
- `agents/claude-hooks/lint-approval.py`, `test_lint_approval.py`, the AGENTS.md commit hook section.
- Other builds are running: dot-rv6 edits the shell guard and `docket-owner.py`, dot-a6g edits `taskfiles/ci.yml`. Stay out of both.
- Read the docket checkout; never commit, stage or edit there. Scratch repos only, with inherited `GIT_*` stripped. Do not file real questions.
- Do not run `task claude:hooks`, `task dot:symlink`, install or sync. Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-78e devserve up`; otherwise use the launch owner dotfiles-lintscope. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-78e/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- Every case in the seam list has a test; the new-allow cases failed before the change.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree and leave it clean (run with PYTHONDONTWRITEBYTECODE=1).
- The report shows the guard's actual output for one allowed and one refused commit in a scratch clone shaped like docket, states whether existing fingerprints change, and lists what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
