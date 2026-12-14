# Brief: dot-v1l

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-mergeadvice on fix/dot-v1l-merge-refusal-advice. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-v1l question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-v1l/report.md, not inside this worktree. Then run `hc send t16s "[dot-v1l report] ~/dev/dotfiles/builds/dot-v1l/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When the guard refuses a pull-request merge, its advice matches the owner's rule: run the merge as one plain command; approval comes only from the owner's Approve on docket's Pull requests screen. It no longer tells agents to file a merge question (ticket dot-v1l).

## Read first
- `docket show dot-v1l`; AGENTS.md "Agent hooks" and the root rule: merge a pull request only after the owner approves that pull request; never file a question to merge.
- `agents/claude-hooks/merge-approval.py`, the place in `block-dangerous-shell.sh` that calls it, and their tests. Find every refusal path that prints the `docket question new ... 'Merge PR?'` line (unclear repository, chained commands, no approval found, others).

## Tickets
dot-v1l. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`. Seam: the hook fed the JSON Claude Code sends, as the existing tests do. Red first: a test that fails while any refusal output contains a docket question command.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d848e8f1ead3ee5a7fe592b2d04bb32c95e51901: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Text only: which merges are allowed or refused does not change, and how an approval is looked up does not change.
- Two distinct messages: (a) unclear target or chained command: say to run `gh pr merge <number> --merge --repo <owner/name>` alone; (b) no approval on record: say the owner approves on docket's Pull requests screen and that agents do not ask for it.
- Check AGENTS.md and any doc in this repo that repeats the old advice and correct it.

## Scope and boundaries
- Allowed paths: `agents/claude-hooks/merge-approval.py`, the merge advice lines in `block-dangerous-shell.sh`, their tests, AGENTS.md. Another build (dot-ieu) is changing how `block-dangerous-shell.sh` detects the bare deletion command: stay out of that part of the file. Tell the coordinator before touching anything else.
- The hooks are live from the MAIN checkout; your worktree copy is not. Never attempt a real merge.
- Public repo: no user name, host name, mount path or key path in tracked files.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-v1l devserve up`; otherwise use the launch owner dotfiles-mergeadvice. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-v1l/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Every acceptance line in dot-v1l holds; the report quotes each refusal message before and after; `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
