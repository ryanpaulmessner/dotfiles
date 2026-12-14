# Brief: dot-ttt.32

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-backupguide on feat/dot-ttt.32-guided-first-run. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-ttt.32 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-ttt.32/report-r2.md, not inside this worktree. Then run `hc send t16s "[dot-ttt.32 report] ~/dev/dotfiles/builds/dot-ttt.32/report-r2.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The owner can get from today's state to a verified first backup and an enabled timer by running one guided script, one small step at a time. He tried the README's first-run section and marked it cannot do: "the steps are hard to follow" (dot-q-e2616121561288e3).

## Read first
- AGENTS.md; `docket show dot-ttt.32` (earlier decisions that still hold); `backup/README.md` (the six first-run steps and the restore drill), `backup/routine.py`, `backup/config.example.toml`, `backup/test_backup.py`.
- The `wizard` skill: it is the pattern for this.

## Tickets
dot-ttt.32. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `wizard` for the script's shape. `writing-for-people` for the README rewrite.
- Test seam: run the script against a scratch HOME/XDG with fake mount points and a stub `restic` on PATH; assert it stops at the first unmet prerequisite with one instruction, resumes when that is met, and never writes without an explicit yes. Add to `backup/test_backup.py` or a sibling test that `task ci:run` already runs.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against f59f783aa353d60b7f8eccc4f058dc5699f3c26b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- One entry point, `backup/first-run.sh` (plus a `task dot:backup-first-run` wrapper if tasks are how the other backup commands are exposed). Rerunnable: each run detects what is already done and starts at the next step.
- Each step: say in one sentence what it is for, show the state it found, then either do it after a yes, or print the single command the owner must run himself (anything needing sudo, such as installing restic) and stop.
- It never asks the owner to set shell variables by hand or to edit a file in an editor mid-flow: it reads the private config, lists the drives it found with size and label, and asks him to pick.
- The passphrase is read with `systemd-ask-password` straight into the 0600 file; never echoed, never in arguments, config or history. It reminds him once to keep a copy off the machine.
- Unchanged safety rules: never opens the vault, never mounts a drive, never deletes from a backup, never runs as root, refuses an existing marker or repository instead of overwriting, preview before the first real run, restore drill from each drive before the timer is enabled.
- The README's first-run section becomes: run the script; what it will ask; how to undo. Keep the reference detail below it.

## Scope and boundaries
- Nothing live changes from a build: never run `task dot:symlink`, `task install` or `task sync`; never touch `~/.config`, `~/.claude` or the owner's drives. Probes use a scratch HOME/XDG and scratch repos.
- Public repo: no user name, host name, mount path, UUID or key path in tracked files. Leave zsh files unformatted.
- Sibling builds are running in other `dotfiles-*` worktrees (pruning epic dot-6el, hook registration dot-xty). Keep edits to shared files (README, AGENTS.md, taskfiles/dotfiles.yml) minimal.
- Allowed paths: `backup/`, the backup task in `taskfiles/`, and the README lines that point at it.
- You read folder names and sizes only: do not open personal files, the vault or the private config's passphrase file. Do not run a real backup, `restic init` on a real drive or `--apply`.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-ttt.32 devserve up`; otherwise use the launch owner dotfiles-backupguide. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-ttt.32/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- A transcript in the report of the script run start to finish against the scratch fixture, and of two reruns that resume mid-way.
- A transcript of it stopping cleanly on this machine at its first unmet prerequisite (read-only checks only).
- Tests and `task ci:run` pass; `shellcheck` clean.
- `## Try it` in the report: the one command the owner runs and what the first screen says.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
