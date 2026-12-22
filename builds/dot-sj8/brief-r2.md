# Brief: dot-sj8

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-house-guard-gate on ci/dot-sj8-house-guard-test. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-sj8`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-sj8 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-sj8 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-sj8/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-sj8/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-sj8 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-sj8/report-r2.md, not inside this worktree. Then run `hc send t2j8 "[dot-sj8 report] ~/dev/dotfiles/builds/dot-sj8/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When Claude hook files change in dotfiles, the hook checks also run skills' `pi/house-guard/test.ts`, which drives the live `~/.claude/hooks`. A guard change that breaks pi's guard then fails before the pull request merges.


## This round
Review finding (Important), from your own residual-risk note. My brief's line "do not change the test to point elsewhere" was meant for test.ts, not for this.

As built, `house-guard:test` checks the main checkout's live `~/.claude/hooks`, not the hooks being committed. A commit that breaks pi's guard would pass until after it merged, which defeats dot-sj8's goal.

Fix:
1. In `house-guard:test`, run node with `HOUSE_GUARD_HOOKS_DIR` set to this checkout's `agents/claude-hooks`. Use `{{.ROOT_DIR}}/agents/claude-hooks` or the equivalent that resolves to the worktree root when run from a worktree. house-guard's `index.ts` reads that variable, so test.ts stays unchanged.
2. Rerun case 3 with no manual env var: removing `'scripts/gate.sh'` from `SCRIPTS` in `lint-approval.py` must now make `task ci:house-guard:test` fail. Restore it and confirm the test passes.
3. Rerun case 4 (a staged hook file runs it in `ci:run`, and nothing staged skips it), and case 1.
4. In AGENTS.md "Checks", say the test runs against this checkout's `agents/claude-hooks`, and drop "the live `~/.claude/hooks` (the main checkout, not this worktree)".
5. Gates as before, then commit on the same branch.

Write the report for this round to `builds/dot-sj8/report-r2.md`.

## Read first
- `AGENTS.md` (this repo), especially "Agent hooks" and "Checks".
- Ticket dot-sj8: `docket show dot-sj8` in the main checkout.
- `taskfiles/ci.yml`: `hooks` (`ci:hooks`, unittest discovery in `agents/claude-hooks`), `claude-hooks:test`, and how `run` (`ci:run`) decides what to run at commit time.
- `lefthook.yml` (commit-msg runs `task ci:run`) and `.github/workflows/` (GitHub runs `ci:hooks`; read only).
- The test itself: `node ~/dev/utils/skills/pi/house-guard/test.ts`. It passes on skills main since sk-em2 (skills PR 199) and prints `all ok`. Read only; never edit the skills repo.


## Tickets
dot-sj8. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
This is task wiring, so prove each case by running the task:
1. With the skills checkout present and node available, `task ci:hooks` runs test.ts and passes.
2. With the checkout variable pointed at a missing folder, or with node missing from PATH, the new task prints one line naming what is missing and exits 0.
3. Temporarily change a protected name in `agents/claude-hooks/lint-approval.py` (do not commit it): the new task fails. Revert it.
4. `task ci:run` runs the new task when a file under `agents/claude-hooks/` or `agents/claude-hooks.json` is staged, and skips it otherwise. Follow how `ci:run` already scopes its checks; if it has no per-path mechanism, run it whenever `claude-hooks:test` runs and say so in the report.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against eb509c5581013d2e07541abdd7fedb11e68dc620: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- A new task (for example `ci:house-guard`) runs `node <skills>/pi/house-guard/test.ts`. `<skills>` defaults to `{{.HOME}}/dev/utils/skills` and can be overridden with a Task variable (for example `SKILLS_DIR`).
- Missing node or a missing checkout is a skip with a clear message, not a failure: GitHub's runners have neither.
- The test uses the live `~/.claude/hooks`, which link to the main checkout, not to this worktree. Note this in the report; do not change the test to point elsewhere.


## Scope and boundaries
- Allowed: `taskfiles/ci.yml`, and the AGENTS.md "Checks" bullets for `ci:run` and `ci:hooks`.
- Off limits: the skills repo, live `~/.claude/settings.json`, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, the guards themselves.
- Sibling: the coordinator may be publishing dot-9iw (`agents/claude-hooks/docket-owner.py` and its test); you don't touch those files.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-sj8 devserve up`; otherwise use the launch owner dotfiles-house-guard-gate. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-sj8/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
Coordinator marks this brief `Small`.
- Each of the four cases above is run, with its output in the report.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
  3. `nice -n 19 task --concurrency 4 ci:fmt:check` → passes
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-sj8 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-house-guard-gate. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
