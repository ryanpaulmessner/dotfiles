# Brief: dot-la3

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-headpin on feat/dot-la3-merge-guard-approved-commit. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-la3 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-la3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-la3/report.md, not inside this worktree. Then run `hc send t16s "[dot-la3 report] ~/dev/dotfiles/builds/dot-la3/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The merge guard lets a pull request merge only when the owner's Approve was recorded for the commit that is still the pull request's head, and the merge command pins that commit (ticket dot-la3).

## Read first
- `docket show dot-la3`; AGENTS.md "Claude shell hook" (merge rules) and the merge line in `agents/dev-root/AGENTS.md` Workflow.
- `agents/claude-hooks/merge-approval.py` and its tests; how `block-dangerous-shell.sh` calls it through the shared shfmt walk.
- The docket side, read-only: `~/dev/utils/docket/builds/docket-fq7/report.md`, section "Proposed dotfiles patch". It gives proposed hunks and the record shape: the answered confirm question gains a `history` list whose last entry has `action: accept` and `head: <40-hex commit>`. Treat the hunks as a proposal to check, not as finished code.
- docket-fq7 is built but NOT installed on this machine. The installed docket writes approvals without `history` heads. Do not try to install or build docket.

## Tickets
dot-la3. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the guard fed PreToolUse JSON as the existing merge tests do, with scratch Git repos, a scratch docket config, scratch question records written in the new shape, and a fake `gh` on PATH that answers `pr view --json headRefOid,state`. Red first: approval recorded at commit A, pull request head now B, merge refused. Then: missing head in the record (old approval), last history entry not an accept, state not OPEN, gh failing, timing out or printing junk, missing pin, duplicate pin, pin not equal to head, `--auto` present, and the allowed case.
- Strip inherited `GIT_*` variables from every scratch Git subprocess.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3e5703903b21f81d46edc017ceb29d585a148b3a: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Owner's rule (docket-fq7): any change to the pull request after Approve asks again. An approval without a recorded head never authorises a merge.
- Read the current head and state with gh at decision time from the pull request's canonical URL; any failure refuses.
- Require a literal `--match-head-commit <40-hex>` on the merge command equal to the current head, so GitHub itself refuses a racing push. Refuse `--auto`.
- The accepted command becomes: `gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>`, still run alone. Every refusal message says what to do next, including how to get the sha (`gh pr view <number> --repo <owner/name> --json headRefOid`) and, for a moved head, that the owner must approve again on the Pull requests screen (never ask him in chat).
- Keep checkout resolution by GitHub origin, the switch file, and the rule that a merge inside a shell string is refused.
- The read-only `gh pr view` the guard runs itself must not be blocked by the guard.

## Scope and boundaries
- `agents/claude-hooks/merge-approval.py`, its tests, AGENTS.md (shell hook section), `agents/dev-root/AGENTS.md` and `docs/specs/herdr-workspace.md` or `agents/README.md` only where they state the merge command form.
- Do not run `gh pr merge` for real, do not call GitHub from tests, and do not touch docket, the skills repo or `~/.claude/settings.json`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync.
- This guard is live from the main checkout the moment it merges, and merging it before docket-fq7 is installed would refuse every merge on this machine. The coordinator owns that ordering; say in the report anything that affects it.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-la3 devserve up`; otherwise use the launch owner dotfiles-headpin. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-la3/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- The ticket's first four acceptance boxes hold (the fifth, docket's comparison, is run by the docket coordinator after merge).
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree.
- The report quotes the guard's actual refusal for a moved head, a missing recorded head and a missing pin, shows the allowed case, lists any place you departed from the proposed hunks and why, and says what was not verified (real docket records in the new shape, a real merge).
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
