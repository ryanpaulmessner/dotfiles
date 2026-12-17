# Brief: dot-b7j

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-facts on refactor/dot-b7j-guards-read-docket-facts. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-b7j`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-b7j --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-b7j question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-b7j/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t16s "[dot-b7j images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-b7j/report.md, not inside this worktree. Then run `hc send t16s "[dot-b7j report] ~/dev/dotfiles/builds/dot-b7j/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The agent guards take the list of owner record locations and owner-only docket commands, and the checkout a pull request belongs to, from docket's read-only queries instead of their own hard-coded copies, with no weaker verdict anywhere (ticket dot-b7j).

## Read first
- `docket show dot-b7j`; AGENTS.md sections "Claude shell hook" and the docket owner paragraphs.
- The contract, read only: `~/dev/utils/docket-split/docs/guard-facts.md` (20 lines; another build's worktree, never write there). The installed `docket` already has both commands: try `docket guard paths --json` and `docket pull checkout <a dotfiles pull URL> --json` from the main checkout.
- `agents/claude-hooks/docket-owner.py`: `STORE_NAME`, `checkout_record`, `check_approval_path`, `data_home`, `invocation` (owner flags and commands), `file_write`. `merge-approval.py`: `checkout(repo)` loops over configured repos and their Git remotes. `block-file-write.py` calls `docket-owner.py`'s `file_write`.
- Tests: `test_docket_owner.py`, `test_merge_approval.py`, `test_file_write.py` (names may differ; list the folder).

## Tickets
dot-b7j. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the guards run as today's tests run them (hook JSON on stdin, scratch repos, scratch XDG directories) with a stand-in `docket` first on PATH that answers the two queries from fixtures. Red first: a record folder and an owner command that exist only in the stand-in's answer are not protected today and must be refused after. Then: `pull checkout` answers other than reason `tracked` with an absolute path refuse the merge (watch_only, unconfigured, ambiguous, wrong_pull, unavailable, null checkout, relative path); docket missing, nonzero, slow, malformed or with unknown keys or value types refuses.
- Before changing anything, write down every location and command the guards protect today and diff it against the live `docket guard paths --json`. Put both lists and the difference in the report.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 5f7f2c9705d3caaec963598b64007c09d55003fa: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Never weaker: anything refused today stays refused even if docket's answer omits it. If today's lists name something docket's answer lacks, keep it protected and report it; do not silently drop it.
- Fail closed: when the query is needed and docket is missing, fails, times out or prints something unexpected, refuse with one line saying what to check. An old docket without the command gets a clear message naming `task docket:install`.
- Per the contract the inventory describes locations, not which writes to allow: keep the existing checks for scratch roots, links, shell parsing and isolated window sessions exactly as they are.
- Keep checking owner flags on unrecognised commands.
- `pull checkout` replaces only the remote loop in `merge-approval.py`. The five-key `pull show` check and the literal head pin are unchanged.
- Cost: at most one `docket guard paths` call per guard invocation, made lazily at the first point it is needed, with a short timeout. Measure the shell guard on an ordinary command (`echo ok`) and on a docket command, before and after, at least 20 runs each, and report medians. Do not add a cache; if the ordinary-command median rises by more than 15 ms, stop and report options instead.
- Run docket with the same trusted environment handling the guards already use (no inherited `GIT_*`; XDG as the guard resolves it).

## Scope and boundaries
- `agents/claude-hooks/docket-owner.py`, `merge-approval.py`, their tests, and the matching AGENTS.md paragraphs.
- Not in scope: `check-file.py` and anything else in the skills repo (pi's guard is the skills coordinator's), `block-dangerous-shell.sh` beyond what a call signature forces (ask first), `agents/claude-hooks.json`, `scripts/claude-hooks.py`, docket itself.
- Do not run a real `gh pr merge`, do not call GitHub from tests, do not run `task claude:hooks`, `task dot:symlink`, install or sync. Never write under any `docket/approvals` folder or the real docket data folder; tests use scratch XDG directories and an unregistered scratch repo.
- These guards are live from the main checkout for every agent command on this machine the moment this merges. Say in the report anything that affects that.
- You may reuse the idea of the earlier session replay (past Bash commands through old and new guard, compare verdicts) if you can find session transcripts under `~/.claude/projects`; read only, print counts and differing commands, never file contents.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-b7j devserve up`; otherwise use the launch owner dotfiles-facts. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-b7j/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- The ticket's How to check holds, each case a named test.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree.
- The report gives: the before/after inventory diff, the timing medians, the replay result or why it was not run, the guard's actual refusal text for a docket-only folder, for a failed query and for a non-tracked checkout, and what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
