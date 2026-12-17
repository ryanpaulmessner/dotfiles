# Brief: dot-ue4

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-approvals on feat/dot-ue4-guard-approval-folders. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-ue4 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-ue4 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-ue4/report.md, not inside this worktree. Then run `hc send t16s "[dot-ue4 report] ~/dev/dotfiles/builds/dot-ue4/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
No agent can create, change or remove a pull request approval record: the Bash guard and the file-write guard refuse every write under the two folders where docket's window will publish approvals (ticket dot-ue4).

## Read first
- `docket show dot-ue4` including its note; AGENTS.md "Agent hooks", "Claude shell hook" (the paragraph on `docket-owner.py` and `block-file-write.py`).
- The docket spec, read-only: `git -C ~/dev/utils/docket show origin/main:docs/specs/pull-approval.md` (run `git -C ~/dev/utils/docket fetch origin` first only if that fails). Choice B is the decided one: receipts at `OWNER/REPO/N/HEAD.json` under `<git common dir>/docket/approvals/` for repos in docket's `repos`, and under `$XDG_DATA_HOME/docket/approvals/` (default `~/.local/share`) for watch-only repos. "Protect both roots with the owner file guards."
- `agents/claude-hooks/docket-owner.py`: today it protects top-level `questions/` and `steps/` folders of checkouts and docket's stores and config. Read `writes`, `outputs`, `destinations`, `checkout_record`, `file_write`, `common` and `check`, and how it handles linked worktrees (they share Git's common directory). Read its tests and `block-file-write.py` with its tests.

## Tickets
dot-ue4. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seams: the shell guard and the file-write guard fed the JSON Claude Code sends, with scratch Git repos (a main checkout plus a linked worktree) and separate scratch XDG config and data homes, as the existing owner tests do. Red first: `Write` to `<common dir>/docket/approvals/o/r/1/abc.json`; then a Bash redirect, `cp`, `mv`, `ln`, `tee`, `mkdir`, `touch` and removal aimed there; the same from the linked worktree by relative and absolute path; the XDG data location with the default and with `XDG_DATA_HOME` set; an inline Python or heredoc script that writes there. Allow cases: reading (`cat`, `ls`, `docket pull show`), writes to `<common dir>/docket/` siblings that are allowed today, and ordinary paths that merely contain the word approvals elsewhere.
- Strip inherited `GIT_*` variables from every scratch Git subprocess (AGENTS.md Checks): a hook-set `GIT_DIR` once reinitialised the calling repository.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against db37dfeb936ce41cd0a3f55ab80116f18ddbf6b3: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Owner decision in docket (docket-q-eb159f21be0f3571): only the docket window writes these folders; agents never do, in any repo.
- Both roots are protected recursively, including creating the folder itself, and for every repo, not only those in docket's `repos`: any Git common directory's `docket/approvals/`.
- Extend the existing owner checks (`docket-owner.py` and its `file_write`); no new hook and no new registration. Keep fail-closed behaviour for unclear targets as it is today.
- Refusal text says: approvals come only from the owner selecting Approve on docket's Pull requests screen; do not ask for approval.
- The merge guard is not changed here: it keeps reading approvals the way dot-la3 left it. Reading moves to the new records in a later docket slice.

## Scope and boundaries
- `agents/claude-hooks/docket-owner.py`, `block-file-write.py` only if needed, their tests, and one or two sentences in AGENTS.md.
- Never create a real `docket/approvals` folder in any real repository or in the real data home, not even to test: scratch directories only. Do not touch docket, the skills repo, `~/.claude/settings.json`, or run `task claude:hooks`, `task dot:symlink`, install or sync.
- These guards are live from the main checkout for every agent on this machine the moment this merges; an over-broad match blocks ordinary work, so the allow cases matter as much as the refusals. Docket itself must still be able to run: the guard checks agent shell commands, and `docket` subcommands that agents may run today must keep working.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-ue4 devserve up`; otherwise use the launch owner dotfiles-approvals. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-ue4/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- The ticket's acceptance boxes hold.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree.
- The report quotes the actual refusal for one Bash write and one Write-tool call, shows the allow cases passing, and says what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
