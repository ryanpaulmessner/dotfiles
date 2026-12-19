# Brief: dot-1kz

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-review-record on fix/dot-1kz-review-record. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-1kz`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-1kz --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-1kz question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-1kz/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-1kz/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-1kz images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-1kz/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-1kz report] ~/dev/dotfiles/builds/dot-1kz/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The guard's built-in list of Git-side docket records includes `docket/review`. Writes to it stay refused when docket's `guard paths` answer is missing or older. The new review question kind's verdicts stay owner-only.


## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (owner records, `guard paths`, MINIMUM fallback).
- Ticket dot-1kz: `docket show dot-1kz` in the main checkout, including the docket coordinator's note on what docket-u0h adds.
- `agents/claude-hooks/docket-owner.py` MINIMUM (around line 70) and dot-9iw's `test_work_branch_is_built_in` in `agents/claude-hooks/test_docket_owner.py` (the pattern to copy).
- docket-u0h's guard facts, now merged in docket (#411): `docket guard paths --json` and `~/dev/utils/docket/docs/guard-facts.md`. Read only.


## Tickets
dot-1kz. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the hook's command-line seam, red first:
1. Writes under `.git/docket/review` are refused when the answer omits it, when falling back on MINIMUM, and from a linked worktree.
2. The review question kind: check whether its verdicts (Accept, Send back) are written to a store the guard already protects, or through a window action already in `owner_ui_send`. Report which. Add a test only if something is missing, and say so.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e6747f6e172e6ca02cc08afce74eb4fa24920a94: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- MINIMUM `git_common` gains `'docket/review'`. `docket review report` is an agent command; don't add it to `owner_commands`.
- No new rule unless seam 2 finds a gap. Report any gap before adding a rule.


## Scope and boundaries
- Allowed: MINIMUM in `agents/claude-hooks/docket-owner.py` and `agents/claude-hooks/test_docket_owner.py`.
- Off limits: the rest of the guard, the docket repo, live `~/.claude/settings.json`, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, the skills repo.
- Sibling builds: dot-qlz (PR open) adds `trash` to `WRITERS` and `REMOVERS` in the same file; the coordinator merges any overlap at publish.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-1kz devserve up`; otherwise use the launch owner dotfiles-review-record. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-1kz/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Seam 1 tests exist and failed before the change. The seam 2 finding is in the report.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-1kz --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-review-record. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
