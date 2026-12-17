# Brief: dot-hal

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-editguard on fix/dot-hal-file-tool-owner-guard. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-hal question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-hal/report.md, not inside this worktree. Then run `hc send t16s "[dot-hal report] ~/dev/dotfiles/builds/dot-hal/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A write to a docket record through Claude Code's Edit or Write tool is refused by the same rule that already guards shell commands and pi's file tools (ticket dot-hal).

## Read first
- AGENTS.md sections "Claude shell hook" and "Claude Stop hook"; `docket show dot-hal`.
- `agents/claude-hooks/docket-owner.py` in full (master now includes dot-9tp: `writes(words, cwd)`, `checkout_record`, the status 3 path), `block-dangerous-shell.sh`, `test_docket_owner.py`.
- How pi calls the rule: `~/dev/utils/skills/pi/house-guard/index.ts` and its `check-file.py` (read only).
- `builds/dot-xty/report.md` in the main checkout: that build adds a tracked hooks registration fragment and a `task claude:hooks` merge task. It is not merged yet.

## Tickets
dot-hal. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the hook entry point: feed a Claude PreToolUse JSON payload (tool_name Edit, Write, NotebookEdit; tool_input.file_path) on stdin to the new adapter and assert the exit code and stderr. Red first: show a record write passing today.
- `diagnosing-bugs` is not needed; the cause is known (no adapter).
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against f59f783aa353d60b7f8eccc4f058dc5699f3c26b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Reuse the existing rule; do not write a second path matcher. A thin adapter that turns the file path into the `writes()` call pi's adapter makes is the target shape.
- Fail closed like the shell hook: a path that is a record, or cannot be resolved while naming one, is refused with the existing wording ("ask the owner through a docket question").
- Claude Code blocks a tool call when a PreToolUse hook exits 2 with the reason on stderr.
- Registration: add the adapter to dot-xty's fragment if that file exists on master when you get there; otherwise report the exact entry to add and do not edit any live settings. The coordinator applies registration.
- Tickets under `tickets/` are not protected records for agents (coordinators edit them through docket); only what `writes()` already refuses.

## Scope and boundaries
- Nothing live changes from a build: never run `task dot:symlink`, `task install` or `task sync`; never touch `~/.config`, `~/.claude` or the owner's drives. Probes use a scratch HOME/XDG and scratch repos.
- Public repo: no user name, host name, mount path, UUID or key path in tracked files. Leave zsh files unformatted.
- Sibling builds are running in other `dotfiles-*` worktrees (pruning epic dot-6el, hook registration dot-xty). Keep edits to shared files (README, AGENTS.md, taskfiles/dotfiles.yml) minimal.
- Allowed paths: `agents/claude-hooks/` (new adapter and its test, minimal change to docket-owner.py only if needed to expose the rule), AGENTS.md hook sections. Tell the coordinator before touching anything else.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-hal devserve up`; otherwise use the launch owner dotfiles-editguard. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-hal/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Every acceptance line in dot-hal holds; `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass; every existing test unchanged. Report what is still not covered (for example MCP file tools).

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
