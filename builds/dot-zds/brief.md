# Brief: dot-zds

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-backupmsg on fix/dot-zds-backup-guide-setting-message. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-zds --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-zds question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-zds/report.md, not inside this worktree. Then run `hc send t16s "[dot-zds report] ~/dev/dotfiles/builds/dot-zds/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When the backup guide stops on a bad private setting or an unreadable item, it tells the owner in plain words which setting or item is wrong and what to do, so he can continue alone (ticket dot-zds).

## Read first
- `docket show dot-zds`; AGENTS.md Checks.
- `backup/first_run.py` (the guide; note the catch-all `Check your settings and mounts: {error}.` at the bottom), `backup/routine.py` (`exclusions` raises `unsafe-home-config` and `unsafe-exclude`; the home job reports `unreadable=N` without names), `backup/config.example.toml`, `backup/README.md`, `backup/test_first_run.py`, `backup/test_backup.py`.
- What happened on 2026-12-14: (1) `password_file` in the owner's private settings still held an angle-bracket placeholder, and the guide printed only `unsafe-home-config`; (2) the home preview reported `unreadable=2` and stopped with `Preview incomplete` without saying which items; the cause was one directory in home owned by another system user.

## Tickets
dot-zds. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the guide run as the existing tests run it, with scratch home, config and state directories and fake tools. Red first: a config whose `password_file` is a placeholder; then one whose `unlocked` or `cipher` is outside home; then a home tree holding a directory the user cannot read.
- Strip inherited `GIT_*` variables from any scratch Git subprocess.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 6288f30612ddc7ecf82e7392dbaebb19829c0ee1: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Messages name the setting key and describe a valid value. They never print the setting's value, and logs keep counting unreadable items without paths (existing privacy rule). The guide may print unreadable item paths to the owner's terminal only, not to the log.
- For a placeholder `password_file` the guide offers a default: a file named `passphrase` inside the private settings folder (the folder the config lives in, mode 0700). On confirmation it writes that path into the private config and continues. That is where the owner's file now lives.
- For unreadable items the guide lists them (cap the list) and names the two ways out: take ownership with sudo, or add the path to the exclude list.
- Do not change what counts as safe or what gets backed up. `routine.py` behaviour for the scheduled job stays the same apart from clearer failure reasons if needed.

## Scope and boundaries
- Files under `backup/` and its tests; README only where the steps change.
- Never read, print or copy the owner's real private settings, passphrase, vault or personal files. Never run the real guide, the real backup or the timer on this machine: tests use scratch directories only. The real backup is live and verified since 2026-12-14; do not touch its state folder or the installed copy under the user's local lib folder.
- Public repo: no user name, host name, mount path or key path in tracked files. Build sessions never push.
- Note for the report: the installed scheduled job is a copy of `routine.py`; say whether your change to `routine.py` (if any) needs the owner to rerun `task dot:backup-enable`.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-zds devserve up`; otherwise use the launch owner dotfiles-backupmsg. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-zds/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- The ticket's three acceptance boxes hold, plus the unreadable-item message above.
- `python3 -B -m unittest discover -s backup` and `task ci:run` pass in the worktree.
- The report quotes the guide's actual output for the placeholder case and the unreadable case from scratch runs, and says what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
