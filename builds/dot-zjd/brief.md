# Brief: dot-zjd

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-stalehold on feat/dot-zjd-stop-hook-stale-holds. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-zjd --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-zjd question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-zjd/report.md, not inside this worktree. Then run `hc send t16s "[dot-zjd report] ~/dev/dotfiles/builds/dot-zjd/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A Claude Code coordinator cannot end its turn while its repo has a stale hold or a build report nobody read: the existing stalled-Go Stop hook also blocks once for those, naming each entry and the accepted moves (ticket dot-zjd).

## Read first
- `docket show dot-zjd` including its note (script location, exit codes and entry shapes from the skills coordinator); AGENTS.md "Agent hooks" and "Claude Stop hook".
- `agents/claude-hooks/stalled-go.py`, `coordinator.py` and `test_stalled_go.py` (merged 2026-12-14 as dot-8d6): this ticket extends that hook.
- Run `python3 "$HOME/.claude/skills/dispatch/scripts/go-state.py"` in the main checkout to see the real output. Keys: `go_outside_queue`, `board`, `unreported` `[{id, report}]`, `stale_holds` `[{id, reason, age_minutes}]`. Exits 0, 3 and 4 all print valid JSON (0 work on the board, 3 hidden go marks, 4 empty board); exit 1 is a failed read with empty stdout.

## Tickets
dot-zjd. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the hook fed the Stop JSON, with a scratch HOME holding a fake `go-state.py` at the skills path and the fake `docket` and `hc` the existing tests use. Fixtures: one stale hold; one unreported report; both plus a stalled ticket (one block, all listed); clean with exit 4; exit 3 with entries; exit 1; script missing; unreadable output; timeout.
- Strip inherited `GIT_*` variables from scratch Git subprocesses.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 6288f30612ddc7ecf82e7392dbaebb19829c0ee1: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Same script, same registration entry: extend `stalled-go.py`, do not add a third Stop hook.
- Run `go-state.py` from `$HOME/.claude/skills/dispatch/scripts/` with the main checkout as cwd, through the Python the hook already uses. Missing file means no check.
- Treat exits 0, 3 and 4 as valid; anything else, empty or unparsable output, or a timeout allows the stop with one stderr line. The docket stalled check and this check fail independently: one being unavailable must not hide the other's findings.
- One block per turn listing everything: stalled tickets, stale holds (id, age, reason) and unreported reports (id, report path). Accepted moves for stale holds and unreported reports, in the refusal text: do it yourself, check the fact directly, or file an owner step and re-hold with `--waits-on owner`; for an unreported report, read it and review the build.
- Global coordinator: same rule dot-8d6 set. It checks only the fallback repos routed to it and its text says to notify the owner once and leave the actions to the repo coordinator.
- Claude Code only; pi is untouched.
- Keep the whole hook inside its 15 second budget; `go-state.py` took well under a second here, but give it its own timeout and keep the existing deadline logic.

## Scope and boundaries
- `agents/claude-hooks/stalled-go.py`, its test, and the AGENTS.md Stop hook section. `agents/claude-hooks.json` and `scripts/claude-hooks.py` only if a change is really needed.
- Do not run `task claude:hooks`, `task dot:symlink`, install or sync; do not touch `~/.claude/settings.json`. The hook is live from the main checkout, so the coordinator sees the change right after merge.
- No changes to the skills repo or docket. If `go-state.py` output is wrong, report it.
- Public repo: no user name, host name or home path in tracked files; the script path is written with `$HOME` or built from the home directory at run time. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-zjd devserve up`; otherwise use the launch owner dotfiles-stalehold. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-zjd/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- The ticket's acceptance boxes hold.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree; the dot-8d6 tests pass unchanged.
- The report quotes the hook's actual block text for a stale hold and for an unreported report, and says what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
