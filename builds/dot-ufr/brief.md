# Brief: dot-ufr

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-crossmerge on fix/dot-ufr-merge-approval-by-pr-repo. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-ufr question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-ufr/report.md, not inside this worktree. Then run `hc send t16s "[dot-ufr report] /home/rpmessner/dev/dotfiles/builds/dot-ufr/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator can merge an owner-approved pull request for any configured docket repo from any working directory, and a docket command whose text merely quotes the merge command is not treated as running it (ticket dot-ufr).

## Read first
- `docket show dot-ufr` including its note; AGENTS.md "Agent hooks" and "Claude shell hook".
- `agents/claude-hooks/merge-approval.py` and its tests (dot-v1l just rewrote its refusal messages), the part of `block-dangerous-shell.sh` that calls it, and how `docket-owner.py` resolves configured checkouts from `repos` in the user's `docket/config.toml`.
- `block-dangerous-shell.sh` now parses commands with shfmt for the removal check (dot-ieu, merged today): read how it tells a command word from quoted data; the second finding is the same class of bug for the merge check.

## Tickets
dot-ufr. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `diagnosing-bugs` then `tdd`. Seam: the hook fed the JSON Claude Code sends, with scratch Git repos (each with a fake GitHub remote), a scratch docket config listing them, and scratch approval records. Red first: approval recorded in repo B, merge of B's pull request run with cwd in repo A, with the repo flag. Second red: a `docket new ... --body` and a `docket note` whose text quotes the merge command.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against bb4b2dba153c3840a2fa812886d88942f12837f6: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The approval is looked up in the pull request's own repo: taken from the repo flag or a pull request URL argument, resolved to a configured docket main checkout by its GitHub remote (https and ssh spellings, with or without the .git suffix). The working directory does not matter when the repo is named.
- No repo flag and no URL: behaviour as today (the working directory's repo).
- No configured checkout matches, or more than one matches: refused, and the message says so and where it looked.
- An approval recorded in a different repo than the pull request's is never accepted.
- Quoted text: reuse the command-word judgement from the removal check rather than writing a third parser. A real merge inside a shell string (`sh -c`, `eval`, and the other wrappers that check knows) is still refused.
- Keep dot-v1l's messages: never print a docket question command.

## Scope and boundaries
- Allowed paths: `agents/claude-hooks/merge-approval.py`, the merge part of `block-dangerous-shell.sh`, their tests, AGENTS.md. Tell the coordinator before touching anything else, including the removal check itself.
- The hooks are live from the MAIN checkout; your worktree copy is not. Never attempt a real merge and never read or write the owner's real docket records or config: scratch repos, scratch XDG config.
- Public repo: no user name, host name, mount path or key path in tracked files.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-ufr devserve up`; otherwise use the launch owner dotfiles-crossmerge. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-ufr/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Every acceptance line in dot-ufr and both points in its note hold; the report has a table of probe commands with the verdict before and after, including: cross-repo with the flag, cross-repo with a URL, no match, two matches, approval in the wrong repo, no flag, the two quoted-text cases, and a real merge inside `sh -c`; `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
