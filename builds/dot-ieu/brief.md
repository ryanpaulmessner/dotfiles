# Brief: dot-ieu

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-quotedwords on fix/dot-ieu-guard-quoted-text. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-ieu question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-ieu/report.md, not inside this worktree. Then run `hc send t16s "[dot-ieu report] ~/dev/dotfiles/builds/dot-ieu/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The shell guard stops refusing commands that only mention the deletion command inside a quoted argument to another program, while a real bare deletion command is still refused (ticket dot-ieu).

## Read first
- `docket show dot-ieu`; AGENTS.md "Agent hooks".
- `agents/claude-hooks/block-dangerous-shell.sh` and its tests; how `agents/claude-hooks/docket-owner.py` already parses shell words (dot-9tp), in case the same parsing can be reused.
- The two refused commands: an `hc send <terminal> "..."` and a `docket new "..." --body "..."` whose double-quoted text contained git's remove subcommand followed by a path. The guard answered that a bare deletion command is blocked.

## Tickets
dot-ieu. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `diagnosing-bugs` then `tdd`. Seam: the hook script itself, fed the JSON Claude Code sends on stdin, as its existing tests do. Red first with both refused commands.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d848e8f1ead3ee5a7fe592b2d04bb32c95e51901: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Judge command words, not text: a word is a command when it starts a simple command (start of line, after `;`, `&&`, `||`, `|`, inside `$(...)`, backticks, or the string given to `sh -c`, `bash -c`, `zsh -c`, `eval`, `xargs`). Text inside a quoted argument to any other program is data.
- When the guard cannot parse a command, it keeps refusing (fail closed).
- Decide deliberately whether git's own remove subcommand is allowed, and pin it with a test; recommended: allowed, since it only stages a deletion and other guards cover destructive git.
- Do not weaken any other rule in the script. Every existing test stays unchanged.

## Scope and boundaries
- Allowed paths: `agents/claude-hooks/block-dangerous-shell.sh`, its tests, AGENTS.md hook sections. Another build (dot-v1l) is changing the merge-approval advice text in the same folder: do not touch `merge-approval.py` or the merge advice line. Tell the coordinator before touching anything else.
- The hooks are live from the MAIN checkout; your worktree copy is not. Test by feeding JSON to your worktree's script, never by trying real deletions.
- Public repo: no user name, host name, mount path or key path in tracked files.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-ieu devserve up`; otherwise use the launch owner dotfiles-quotedwords. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-ieu/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Every acceptance line in dot-ieu holds; a table in the report lists each probe command with the result before and after, including at least: both original refusals, a commit message mentioning the word, the bare command after each separator, inside `sh -c`, via `xargs`, with a leading backslash, and with an absolute path; `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
