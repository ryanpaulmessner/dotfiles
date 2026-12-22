# Brief: dot-dce

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-record-folders on fix/dot-dce-record-folder-moves. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-dce`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-dce --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-dce question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-dce/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-dce/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-dce images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-dce/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-dce report] ~/dev/dotfiles/builds/dot-dce/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Agents can't move or delete a folder that contains docket's protected records, such as the data root, `~/.local/share`, `<repo>/.git` or `<repo>/.git/docket`. Paths at or inside a protected store stay refused as today, and unrelated writes stay allowed.


## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (owner records, `guard paths`, fail closed).
- Ticket dot-dce: `docket show dot-dce` in the main checkout, with the reproduced allowed cases.
- `agents/claude-hooks/docket-owner.py`: `WRITERS` (around line 414), `destinations()` (around line 673; `mv` yields every operand, so sources are already checked), and the function that decides whether a resolved destination is protected. Today it matches a path at or under a protected store, not a store under the path.
- `agents/claude-hooks/test_docket_owner.py` for the scratch-repo and XDG test setup; follow the AGENTS.md "owner tests" rule (unregistered Git repo, separate XDG config, data and runtime directories).


## Tickets
dot-dce. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the hook's command-line seam, red first, inside the test's own XDG and Git sandbox:
1. Refused after the change: `mv <data root> /tmp/x`, `mv --target-directory=/tmp/x <data root>`, `mv <data root>/ /tmp/x`, `mv <parent of data root> /tmp/x`, `mv <repo>/.git/docket /tmp/x`, `mv <repo>/.git /tmp/x`, `/usr/bin/rm -rf <data root>`, `rmdir <repo>/.git/docket`, `find <data root> -delete`.
2. Still allowed: `mv /tmp/a /tmp/b`, `mv <sibling of data root that holds no docket data> /tmp/x`, `cp -r <data root> /tmp/x` (cp reads its source), `ls <data root>`.
3. Still refused as today: `/usr/bin/rm -rf <data root>/records`, `mv -t /tmp/x <data root>/records`.
4. The fallback (no `guard paths` answer) refuses the seam 1 cases using MINIMUM.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 0f8fbc33e9518e05b9a4dd5d41663a4341816890: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Treat a writer's target as protected when it is a protected path, inside one, or an ancestor of one. Apply the ancestor rule to the same resolved targets the guard already checks; no new parser.
- Use the existing `guard paths` answer and MINIMUM; no new docket query.
- Tracked `tickets/` folders stay out of scope (Git recovers them).
- Keep failing closed.


## Scope and boundaries
- Allowed: `agents/claude-hooks/docket-owner.py` and `agents/claude-hooks/test_docket_owner.py`.
- Off limits: `block-dangerous-shell.sh`, `block-file-write.py` (it calls `file_write`; report whether the ancestor rule reaches it, don't change it), live `~/.claude/settings.json`, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, the skills repo. Never run a seam command outside the test sandbox.
- Sibling build running now in this repo: dot-slp (MINIMUM `owner_commands` in `docket-owner.py` and its test). The coordinator merges any overlap at publish.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-dce devserve up`; otherwise use the launch owner dotfiles-record-folders. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-dce/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- Tests for all four seams exist, and seam 1 failed before the change.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-dce --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-record-folders. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
