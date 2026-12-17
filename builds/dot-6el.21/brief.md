# Brief: dot-6el.21

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-planprune on docs/dot-6el.21-remove-old-plans. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-6el.21 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-6el.21/report.md, not inside this worktree. Then run `hc send t16s "[dot-6el.21 report] ~/dev/dotfiles/builds/dot-6el.21/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
docs/ and the README no longer carry old plans, roadmaps or todo lists. The owner looked at the 255-item inventory and said "they can all go" (dot-q-1a80426891f8b232); none becomes a ticket.

## Read first
- AGENTS.md; `docket show dot-6el.21`; `builds/dot-6el.14/report.md` in the main checkout: its source key names every file and line range that holds plan text.
- Master already includes dot-6el.8 (WSL, WezTerm and several plan docs deleted) and dot-6el.18 (README release text). Start from the files as they are now, not from the report's line numbers.

## Tickets
dot-6el.21. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- No TDD seam. `writing-for-people` for any sentence you rewrite. Script the relative-link check (see builds/dot-6el.13/report.md for one that works).
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 653b7f8cdaa25b210c5eef52ced261e3053c9340: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- All plan, roadmap and todo text goes; no item is carried forward.
- Records stay: `docs/sessions/`, `docs/specs/`, `docs/briefs/`, tickets, CHANGELOG.md.
- Reference content stays (how to install, the key reference for keys that exist). Remove only promises and unwired keys.

## Scope and boundaries
- Allowed paths: `docs/` (not sessions, specs, briefs), README.md, KEYBINDINGS.md, installer/README.md.
- Sibling builds not yet merged touch the same files: dot-6el.13 (docs fixes, session archive, `docs/README.md` index), dot-6el.7 (tmux keys in KEYBINDINGS.md and README, `docs/ROADMAP.md` lines), dot-6el.9 (`docs/config-links.md`, AGENTS.md). Do not wait; keep edits to whole-section removals so integration conflicts are small, and list in the report each file a sibling also changes.
- Nothing live changes: no `task dot:symlink`, `install` or `sync`. Public repo: no user name, host name, mount path or key path in tracked files.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-6el.21 devserve up`; otherwise use the launch owner dotfiles-planprune. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-6el.21/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Every acceptance line in dot-6el.21 holds with shown output; `task dot:leaks` and `task ci:run` pass; conventional commits ending `(dot-6el.21)`. First commit: the ticket file plus tickets/dot-6el.md copied from ~/dev/dotfiles/tickets/ (docket check needs the parent).

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
