# Brief: dot-mvx

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-shfmt-timeout on fix/dot-mvx-shfmt-timeout. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-mvx`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-mvx --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-mvx question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-mvx/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-mvx/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-mvx images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-mvx/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-mvx report] ~/dev/dotfiles/builds/dot-mvx/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Under load, the Claude and pi guards no longer refuse legitimate commands because `shfmt` was slow to start. They still refuse when `shfmt` is missing, fails on both dialects, or hangs.


## Read first
- `AGENTS.md` (this repo), especially "Agent hooks" and "Claude shell hook". Hooks fail closed, and each hook has a 15-second budget.
- Ticket dot-mvx: `docket show dot-mvx` in the main checkout.
- `agents/claude-hooks/docket-owner.py` `shell_tree()` (line ~229): `shfmt -ln <dialect> --to-json` with `timeout=1`, tried for bash, then zsh. A timeout is a SubprocessError, which becomes QueryFailure and a refusal. Find every caller and any other `shfmt` call in `agents/claude-hooks/` (for example the removal check's walk) that uses the same short limit.
- The observed failure (dot-sj8 build, 2026-12-19): skills' `pi/house-guard/test.ts`, run under `ci:run`'s parallel load, failed `allow docket dep rm docket-dnc.11 docket-dnc.17` once in 3 runs. The test passed on every other run.
- `shfmt` here resolves through a mise shim (`~/.local/share/mise/shims/shfmt`), whose start-up is slower than a direct binary.


## Tickets
dot-mvx. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
Use `diagnosing-bugs` first: reproduce before fixing, and show the reproduction in the report. Then `tdd` at the hook's command-line seam, as the existing tests in `agents/claude-hooks/test_docket_owner.py` do:
1. A stand-in `shfmt` on PATH that sleeps a little longer than 1 second, then runs the real one: `docket dep rm a b` is refused before the fix and allowed after.
2. A stand-in `shfmt` that hangs past the new limit: still refused.
3. A missing `shfmt`, or one that fails on both dialects: still refused, as today.
Use the smallest sleeps that prove each case, so the suite stays quick.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against f6bba11ad10e742fa175a505bfb3b69917f927d5: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Keep failing closed. Change only how long the guard waits, and anything the reproduction shows is wasted, such as re-resolving the shim for each dialect.
- The total wait across both dialects, plus the rest of the hook, must stay well inside the 15-second hook budget. Pick the limit from the reproduction's measurements and say why in the report.
- If the reproduction points somewhere other than the shfmt limit, stop and report before changing anything.


## Scope and boundaries
- Allowed: `agents/claude-hooks/docket-owner.py`, any other `agents/claude-hooks/*` script with the same `shfmt` limit, and their tests.
- Off limits: live `~/.claude/settings.json`, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, the skills repo, and what the guard allows or refuses once `shfmt` has answered.
- No sibling builds in this repo.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-mvx devserve up`; otherwise use the launch owner dotfiles-shfmt-timeout. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-mvx/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- The reproduction is shown, and tests for all three seams exist; seam 1 failed before the change.
- `nice -n 19 task --concurrency 4 ci:house-guard:test` passes 10 times in a row while `nice -n 19 task --concurrency 4 ci:hooks` runs alongside it. Report the counts.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-mvx --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-shfmt-timeout. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
