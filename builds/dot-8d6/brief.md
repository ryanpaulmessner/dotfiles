# Brief: dot-8d6

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-stalled on feat/dot-8d6-stalled-go-stop-hook. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-8d6 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-8d6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-8d6/report.md, not inside this worktree. Then run `hc send t16s "[dot-8d6 report] /home/rpmessner/dev/dotfiles/builds/dot-8d6/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A Claude Code coordinator cannot end its turn while a ticket with the owner's Go has no build, hold, ask, review or blocker: a Stop hook blocks the stop once and lists each stalled ticket with the three ways out (ticket dot-8d6).

## Read first
- `docket show dot-8d6` including its note; AGENTS.md "Agent hooks" and "Claude Stop hook".
- `agents/claude-hooks/recorded-asks.py` and its tests: the existing coordinator Stop hook. It already decides who counts as a coordinator (Herdr `role=coordinator` label or configured docket main checkout; builds, linked worktrees, subagents and `stop_hook_active` continuations excluded) and blocks once.
- `agents/claude-hooks.json` and `scripts/claude-hooks.py` (how hooks are registered and which scripts are required), and the hook table in AGENTS.md.
- Run `docket stalled --json` in the main checkout to see the real output. Shape: `{"tickets":[{"id","title","accounted":{"kind":"building|asked|held|in_review|blocked_by|stalled", ...}}],"skipped":[...]}`. Kind fields: building.terminal, asked.id, held.reason, in_review.pull, blocked_by.ticket and .reason, stalled.root and .why. `tickets` lists every open non-epic Go ticket, not only stalled ones. `skipped` is non-empty when terminals or pull requests could not be read, and then `stalled` may be overcounted. Exit 0 on success even with stalled tickets, 2 on failure.

## Tickets
dot-8d6. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the hook script fed the JSON Claude Code sends to a Stop hook, with a fake `docket` first on PATH that prints a fixture. Fixtures at least: one stalled ticket (blocks, names the ticket and the three ways out), all accounted (silent, exit 0), non-empty `skipped`, docket missing, docket exit 2, `stop_hook_active` true, a non-coordinator session.
- Strip inherited `GIT_*` variables from every scratch Git subprocess in tests (AGENTS.md Checks): a hook-set `GIT_DIR` once reinitialized the calling repo.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against c4e2134080f4398c0be85622ecd4026c5fdf11a4: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Claude Code only; pi is left alone (owner, dot-q-cc0e8ec0a06d2bea).
- Only tickets whose `accounted.kind` is `stalled` count. The hook does not re-derive that judgement.
- When `skipped` is non-empty, do not block: print one stderr line saying the stalled list could not be trusted.
- Silent (exit 0, one stderr line) when docket is missing, times out or fails.
- Blocks at most once per turn: honor `stop_hook_active` the way `recorded-asks.py` does.
- Reuse the coordinator test from `recorded-asks.py` by sharing it, not by copying it; keep the two hooks as separate scripts.
- Repos covered: the repo the session coordinates (its configured docket main checkout). For the global coordinator also its fallback repos: find how that is recorded before designing it, and send a question if no existing record says which repos those are.

## Scope and boundaries
- New script under `agents/claude-hooks/`, its test, the fragment `agents/claude-hooks.json`, the required list in `scripts/claude-hooks.py`, and the AGENTS.md hook table plus a short section.
- Do not run `task claude:hooks`, `task dot:symlink`, install or sync; do not touch `~/.claude/settings.json`. The coordinator registers the hook after merge.
- Do not change `recorded-asks.py` behavior beyond extracting the shared coordinator test; its tests must still pass unchanged.
- No changes to docket. If `docket stalled` output is wrong or lacks something, report it instead of working around it.
- Public repo: no user name, host name, home path or key path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-8d6 devserve up`; otherwise use the launch owner dotfiles-stalled. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-8d6/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- The four acceptance boxes in the ticket hold, with the pi line dropped per the owner's pick.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree.
- The report shows the hook's actual output for a stalled fixture and for a clean one, and says what was not verified (the live registered hook cannot be tried before merge).
- Work is committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
