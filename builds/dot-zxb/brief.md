# Brief: dot-zxb

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-git-limits on fix/dot-zxb-git-limits. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-zxb`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-zxb --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-zxb question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-zxb/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-zxb/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-zxb images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-zxb/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-zxb report] ~/dev/dotfiles/builds/dot-zxb/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A hung or very slow `git` can no longer make the guards wait out the hook's 15 seconds. They refuse quickly with a message naming git. Every verdict is unchanged once git answers.


## Read first
- `AGENTS.md` (this repo): "Agent hooks", "Claude shell hook" (fail closed, 15-second budget per hook command).
- Ticket dot-zxb: `docket show dot-zxb` in the main checkout.
- `agents/claude-hooks/branch-ticket.py`: `git rev-parse --show-toplevel` with no timeout. Measured by dot-dci: with a hung `git`, `git push origin feat-x:feat-x` waited past 25 s.
- `agents/claude-hooks/docket-owner.py`: `checkout_record()` and `common()`, which run `git rev-parse` (3 s each) and aren't cached. One write into a `questions/` path made two calls, 10.05 s in total with docket hanging.
- The pattern to follow: dot-mvx (`PATHS_LIMIT`, `PARSER_LIMIT`, a cached `parser_deadline()` in `docket-owner.py`) and dot-dci (PR 120, the same in `block-dangerous-shell.sh`, with a named timeout message).
- How these scripts are called: `branch-ticket.py` and `docket-owner.py` both run inside `block-dangerous-shell.sh`'s single 15-second budget. `block-file-write.py` loads `docket-owner.py` through `runpy`.


## Tickets
dot-zxb. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the hook's command-line seam, with a stand-in `git` on PATH (strip inherited `GIT_*` variables, as AGENTS.md "Checks" says), red first:
1. `git` hangs: a push (`git push origin feat-x:feat-x`) is refused within the new limit with a message naming git, not after the hook timeout.
2. `git` hangs: a write to a record-like path (for example `questions/a`) through `block-file-write.py` is refused within the limit, and the lookups share one deadline, so two lookups can't double the wait.
3. `git` slow but answering, within the limit: every verdict is the same as today (an allowed push stays allowed, and a refused record write stays refused).
4. `git` missing: refused as today.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 30c5fb0fb3b535a68aba0a3969deabf6848042bb: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Keep failing closed. Add limits and messages only.
- Cache `git rev-parse` results per hook run where the same question is asked twice, or share one git deadline, whichever the code makes simpler. Explain which in the report.
- Size the limits so the measured worst case of the whole `block-dangerous-shell.sh` run stays well inside 15 s. That run includes docket's 4 s, the parsers' 3 s each and these git waits. Report the measured worst case.


## Scope and boundaries
- Allowed: `agents/claude-hooks/branch-ticket.py`, `agents/claude-hooks/docket-owner.py`, and their tests.
- Off limits: `block-dangerous-shell.sh` (dot-dci, PR 120, merging now), live `~/.claude/settings.json`, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, and the skills repo.
- No sibling builds in this repo.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-zxb devserve up`; otherwise use the launch owner dotfiles-git-limits. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-zxb/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- Tests for all four seams exist, and seams 1 and 2 failed before the change.
- The measured worst case is reported.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-zxb --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-git-limits. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
