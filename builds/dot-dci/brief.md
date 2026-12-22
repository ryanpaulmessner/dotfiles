# Brief: dot-dci

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-removal-parser on fix/dot-dci-removal-parser-limit. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-dci`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-dci --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-dci question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-dci/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-dci/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-dci images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-dci/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-dci report] ~/dev/dotfiles/builds/dot-dci/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
If `shfmt` hangs during the removal check, the shell guard refuses within a few seconds with a clear message, instead of hanging until the hook's 15-second timeout ends it. Nothing the check allows or refuses changes once `shfmt` answers.


## Read first
- `AGENTS.md` (this repo), especially "Agent hooks" and "Claude shell hook" (the removal check, fail closed, 15-second hook budget).
- Ticket dot-dci: `docket show dot-dci` in the main checkout.
- `agents/claude-hooks/block-dangerous-shell.sh`: the embedded Python removal check (from line ~64), especially `parse()` (line ~299). Its `shfmt -ln <dialect> --to-json` call (line ~306) has no `timeout`. `parse()` can run more than once per hook run, because it reparses shell strings.
- What happens today on a timeout or hang: the Python block's output becomes the refusal reason, and a `TimeoutExpired` would escape as a traceback. Check this, and check what reaches the user.
- dot-mvx (merged, PR 117), for the pattern to follow: `agents/claude-hooks/docket-owner.py` `PATHS_LIMIT = 4`, `PARSER_LIMIT = 3`, and `parser_deadline()`, where one deadline is shared by every parse in a run.
- The same `block-dangerous-shell.sh` run also calls `docket-owner.py`. Its worst case is about 10 s: guard paths 4 s, parser 3 s, `git rev-parse` 3 s, plus start-up. Measure whether both share the hook's single 15-second budget, and size this limit so the whole worst case stays inside it.
- `agents/claude-hooks/test_dangerous_shell.py`: existing fixtures and stand-in style.


## Tickets
dot-dci. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the hook's command-line seam (`block-dangerous-shell.sh` with a JSON payload), with a stand-in `shfmt` on PATH, red first:
1. `shfmt` slow but answering, within the new limit (for example 1.2 s, then the real `shfmt`): a removal command the check allows today (for example `/usr/bin/rm /tmp/x`) is still allowed, and a bare `rm x` is still refused with the bare-rm message.
2. `shfmt` hangs: refused within the limit plus start-up, with a clear one-line message naming the parser (not a traceback). This fails before the change, either on time or on the message.
3. Several parses in one run share one deadline, as in dot-mvx: a test that fails if the limit is reset for each parse.
4. `shfmt` missing, or failing both dialects: still refused, as today.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 5d951edae7ca741b138e67df22bc1b4350d35c4b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Keep failing closed. Add only a time limit and a clear refusal message.
- One deadline per hook run, shared by every `parse()` call and both dialects.
- Size the limit from measurement: the hook's full worst case must stay well inside 15 s. Say how in the report.


## Scope and boundaries
- Allowed: `agents/claude-hooks/block-dangerous-shell.sh` and `agents/claude-hooks/test_dangerous_shell.py`.
- Off limits: `docket-owner.py` (done in dot-mvx), the other guards, live `~/.claude/settings.json`, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, and the skills repo.
- No sibling builds in this repo.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-dci devserve up`; otherwise use the launch owner dotfiles-removal-parser. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-dci/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
Coordinator marks this brief `Small`.
- Tests for all four seams exist, and seams 2 and 3 failed before the change.
- Report the measured worst case: with `shfmt`, docket and git all hanging, the time the full hook takes to refuse.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-dci --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-removal-parser. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
