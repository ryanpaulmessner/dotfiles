# Brief: dot-w76

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-plugins on feat/dot-w76-guard-claude-plugin-installs. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-w76 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-w76 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-w76/report.md, not inside this worktree. Then run `hc send t16s "[dot-w76 report] ~/dev/dotfiles/builds/dot-w76/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
An agent can no longer install or change Claude Code plugins from its shell: the Bash guard refuses those commands and tells the agent to leave them to the owner, and the root agent instructions say the same (ticket dot-w76).

## Read first
- `docket show dot-w76` including its note; AGENTS.md "Agent hooks" and "Claude shell hook".
- The cause report in the skills checkout: `~/dev/utils/skills/builds/sk-oa3/report.md` (read-only).
- `agents/claude-hooks/block-dangerous-shell.sh`: the removal and merge checks share one walk over shfmt's JSON syntax tree, which judges command words through wrappers (sh -c, eval, xargs, env, sudo, timeout, find -exec and so on) and treats quoted text as data. The new check belongs on that same walk. Read its tests in the same folder.
- `agents/dev-root/AGENTS.md`, section "Environment". That file is the canonical root instructions; CLAUDE.md and others are symlinks to it.
- Run `claude plugin --help` and `claude plugin marketplace --help` (help only) to confirm the real subcommand names and aliases before writing the list.

## Tickets
dot-w76. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the shell guard fed the PreToolUse JSON Claude Code sends, as its existing tests do. Red first: `claude plugin install <name>`; then enable, update, uninstall, the marketplace add form, any aliases help shows, the same inside wrappers the walk already handles, and with global flags before the subcommand. Allow cases: `claude plugin list`, help, a `docket note` or `hc send` whose quoted text mentions the command, and unrelated `claude` commands.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 464761d2ac6d4bff0c8ce106dc0e6b44253cf21e: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Owner chose the rule for agents with no live reproduction first (skills question sk-q-29d2348ae9b0e020).
- Refusal message, exactly: `leave Claude plugin installs to the owner, with no sessions open`.
- Refuse install, enable, update, uninstall and marketplace add. If help shows other subcommands that change which plugins load (for example disable, or marketplace remove or update), refuse those too and list them in the report; read-only subcommands stay allowed.
- Same guard script and the shared walk; no new hook registration. Fails closed like the removal check when the command cannot be parsed and looks like a candidate.
- The AGENTS.md line, under Environment: Claude Code plugins are installed only by the owner with no sessions open; never answer another session's dialog. Keep it to one bullet.
- Claude Code guard only. Whether pi's house-guard needs the same rule is a note for the report, not work for this build.

## Scope and boundaries
- `agents/claude-hooks/block-dangerous-shell.sh`, its tests, `agents/dev-root/AGENTS.md` and the dotfiles AGENTS.md shell hook section (one sentence).
- Never run a plugin install, enable, update, uninstall or marketplace command yourself, not even to test: use help output and the guard's tests only. Do not run `task claude:hooks`, `task dot:symlink`, install or sync, and do not touch `~/.claude/settings.json`.
- The guard is live from the main checkout for every session on this machine the moment it merges: an over-broad match would block ordinary work, so the allow cases matter as much as the refusals.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-w76 devserve up`; otherwise use the launch owner dotfiles-plugins. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-w76/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- The ticket's four acceptance boxes hold.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree.
- The report lists every refused subcommand with the guard's actual output for one, shows two allow cases passing, and says what was not verified.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
