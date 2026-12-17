# Brief: dot-qgq

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-editpath on fix/dot-qgq-file-edit-destination-only. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-qgq question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-qgq/report.md, not inside this worktree. Then run `hc send t16s "[dot-qgq report] ~/dev/dotfiles/builds/dot-qgq/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A file-tool edit is judged only by where it writes. Text that mentions the owner flag, tickets, questions, steps or go marks never causes a refusal; an edit whose path is a protected record is still refused (ticket dot-qgq, priority 1: it is blocking a skills build).

## Read first
- AGENTS.md "Claude shell hook" and "Agent hooks"; `docket show dot-qgq` including both notes (two repros from the skills coordinator).
- `agents/claude-hooks/docket-owner.py` on master (includes dot-9tp: script parsing, `outputs`, `writes(words, cwd)`, `checkout_record`), `test_docket_owner.py`.
- How pi calls it today: `~/dev/utils/skills/pi/house-guard/check-file.py` and `index.ts` (read only; do not edit the skills repo).
- The unmerged Claude adapter in ~/dev/dotfiles-editguard (`agents/claude-hooks/block-file-write.py`, branch fix/dot-hal-file-tool-owner-guard): it copies pi's call shape and waits on your result.

## Tickets
dot-qgq. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `diagnosing-bugs` then `tdd`. Seam: the entry point pi uses (run the real check-file.py against the worktree's docket-owner.py with a scratch config and scratch repos) and, for the new function, a direct subprocess test in agents/claude-hooks. Red first with both repros from the ticket.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 9e5562cee904565bfe6c3795ac55d98117b309e6: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Add one small public function in docket-owner.py for file tools, taking a destination path and cwd only (name it for what it does, for example `file_write(path, cwd)`), built on the existing record tests. No text parameter.
- `writes(words, cwd)` keeps its signature and behaviour for shell commands; every existing test stays unchanged.
- The legacy rule that a ticket edit mentioning go is refused does not apply to file tools once text is not scanned. Say in the report exactly which protections file edits lose by this (go marks now live in the go store, which stays protected by path) and whether any of them needs a path rule instead.
- The skills repo's check-file.py must switch to the new function: write the exact replacement lines in the report for the skills coordinator (t75). If the old call shape can be made safe without a skills change, prefer that and say so.
- Fail closed stays for paths: a path that cannot be resolved while it names a record location is refused.

## Scope and boundaries
- Allowed paths: `agents/claude-hooks/docket-owner.py`, its tests, AGENTS.md hook sections. Tell the coordinator before touching anything else.
- The hooks are live from the MAIN checkout for Claude Code and pi; your worktree copy is not live. Never ask, answer or mark anything in the owner's real repos; use scratch repos and a scratch XDG config. If the guard refuses your scratch setup, report the exact command; do not work around it.
- Public repo: no user name, host name, mount path or key path in tracked files.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-qgq devserve up`; otherwise use the launch owner dotfiles-editpath. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-qgq/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Every acceptance line in dot-qgq holds; `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass; the report gives the exact check-file.py change for skills and the one for the dot-hal adapter.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
