# Brief: dot-22c

## Standing rules
- You are a build session. Your coordinator is the session in Herdr terminal t2b. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-linked-guards on feat/dot-22c-linked-guards. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-22c`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-22c --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by PID. Never `pkill`, `killall` or any kill by name or pattern (`pkill -f "mix phx.server"` stops every server on the machine and other sessions' previews too).
- A feature with states (a status, a mode, a flow with steps, a draft and published pair) is built on a declared state machine: read the `principles` skill's `state-machine-skeleton` before you write state logic. Server: a transition table as data and a pure step function. Browser JavaScript: an XState v6 machine on the newest beta (`npm view xstate dist-tags.beta`). A state decided by `if`/`case` outside the machine is a review finding.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2b "[dot-22c question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/dotfiles/builds/dot-22c/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2b "[dot-22c images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-22c/report.md, not inside this worktree. Then run `hc send t2b "[dot-22c report] ~/dev/dotfiles/builds/dot-22c/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When a Docket ticket folder is linked to a separate code repo, the shell guard enforces where agents may merge and push in that code repo. Repos without a link behave exactly as now.


## Read first
AGENTS.md in this worktree (Claude shell hook and Agent hooks sections) and `docket show dot-22c` in the ticket main checkout. Then agents/claude-hooks/block-dangerous-shell.sh (around the merge-approval switch near line 347), branch-ticket.py, merge-approval.py, role_commands.py and their tests.
Upstream facts, read-only:
- Docket: a linked ticket folder's committed docket.toml sets `code_repo` (a path) and `work_branch`. `docket branch --json` run in the ticket folder reports the target branch. Docket now refuses approval for a pull request into any branch other than the work branch (docket-v2x, ~/dev/utils/docket crates/docket-core/src/config/link.rs and pull/receipt/store.rs).
- Skills: `closeout.py publish` for a linked repo pushes only `refs/heads/<feature>:refs/heads/<feature>` from inside the script (~/dev/skills skills/dispatch/scripts/closeout.py, function `push`). The Bash guard sees the `closeout.py publish` command, not that inner push.


## Tickets
dot-22c. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
Test at the real hooks with inert hook JSON on stdin, disposable Git repos, a disposable HOME and XDG config, and stubbed `hc`, `docket` and `gh`, extending the existing fixtures. Capture each new case failing first. Use `tdd`. Strip inherited `GIT_*` variables in every scratch Git subprocess.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 210b7477788ff2cddb7d9b260edc7043dbacdd93: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Find a link from the code repo side: read the listed ticket folders from the local Docket config (`~/.config/docket/config.toml`, honouring `XDG_CONFIG_HOME`), and match a folder whose committed `code_repo` resolves to this checkout. That config is the local file outside this repo that holds private repo names; never put real names in tracked code, tests or docs. If a different local source is needed, ask first.
- In a linked code repo: refuse `gh pr merge` into any base other than the link's `work_branch`. A merge into the work branch still needs the recorded approval for the current head, as unlinked repos do today.
- In a linked code repo, refuse every direct `git push`. Builds, owner chats and coordinators push only through `closeout.py publish`, which runs its own push. Refuse pushes to the work branch and the default branch, and every force push form (`-f`, `--force`, `--force-with-lease`, `+refspec`, `--mirror`, `--delete`/`:ref`), whatever the role.
- `closeout.py publish` runs in the ticket folder, not the code repo. For a linked folder, allow it only from the repo coordinator (`role=coordinator` without a scope label); refuse it from builds (ticket label), owner chats and scoped coordinators. Check what role_commands.py already refuses and reuse it.
- Failure closes: a missing or unreadable Docket config, ticket folder docket.toml or link, or an ambiguous match (two folders linking one checkout), refuses in a checkout that might be linked. Name the reason in the refusal.
- Do not switch on the merge approval check (`require-merge-approval`) for linked repos and do not relax any existing rule. Test merge-approval.py against a linked fixture, but leave enabling it to the owner.


## Scope and boundaries
agents/claude-hooks/block-dangerous-shell.sh and the Python helpers it calls (a new helper module is fine), their tests, and the Claude shell hook section of AGENTS.md. The repository is public: made-up repo and branch names and synthetic paths only; never the app, team, people or local paths. Leave recorded-asks.py, stalled-go.py, lint-approval.py, block-sensitive-commit.sh, live settings, ~/.claude/hooks, the Docket config and Docket records alone. Never run a real push, merge or `gh` write while testing.
No install, push, PR or merge.


## Browser checks
None. No app or preview.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-22c devserve up`; otherwise use the launch owner dotfiles-linked-guards. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-22c/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- Tests that failed first cover each check in the ticket's How to check: a merge into a non-permitted target refused; one into the work branch still needing the recorded approval for the current head; a feature push allowed only through the publish command and refused as a direct command from a build, an owner chat and a coordinator; work-branch and default-branch pushes and each force push form refused; missing or unreadable link, config or ambiguous match refused; unlinked repos giving the same results as before (run the existing tests unchanged); merge-approval.py exercised against a linked fixture.
- `git diff master | grep -iE '<any private name you saw while reading>'` finds nothing; report the terms you checked, but do not write them in the repo.
- With /opt/homebrew/bin first on PATH: the focused test files, `task ci:hooks`, `task -C 4 ci:run` and `git diff --check` pass. The machine can be busy and guard tests have short time limits: rerun an unrelated failure alone and report both results. Run tests with `python3 -B` so no `__pycache__` is left in the worktree.
- Commit locally with a conventional message containing (dot-22c) and no attribution trailer. Report the SHA, evidence, risks and remaining gaps.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
