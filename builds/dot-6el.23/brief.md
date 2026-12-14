# Brief: dot-6el.23

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-leftovers on fix/dot-6el.23-migration-moves-leftovers. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-6el.23 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-6el.23/report.md, not inside this worktree. Then run `hc send t16s "[dot-6el.23 report] ~/dev/dotfiles/builds/dot-6el.23/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
After the link migration, no leftover runtime files from the old folder links remain in the checkout, and `task ci:run` passes in a checkout that has them or tells the owner in one line to migrate (ticket dot-6el.23, priority 1: the main checkout's commit hook fails today).

## Read first
- `docket show dot-6el.23` and `docket show dot-6el.9`; AGENTS.md sections on live files, Omarchy and Herdr.
- `scripts/config-files.sh` (modes plan, migrate, link, check), `scripts/test-herdr-symlink.py`, `docs/config-links.md`, `.typos.toml`, `taskfiles/ci.yml`.
- The earlier build's reports: `~/dev/dotfiles/builds/dot-6el.9/report-r3.md` and `report-r4.md`.
- Read only, as the real case: in `~/dev/dotfiles` run `git status --short -- config` and `typos --format brief`. Today that shows untracked `config/tmux/plugins/` (41 spelling findings) and helper files under `config/herdr-app/mods/copy` and `leader`. The owner has NOT run the migration yet: both folder links still point into that checkout.

## Tickets
dot-6el.23. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the existing scratch-HOME seam (`scripts/test-herdr-symlink.py` runs the real Task command in a disposable checkout). Red first: a disposable checkout with an old folder link and untracked plugin files; after `task dot:migrate-links` the files are still in the checkout and `typos` fails.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d848e8f1ead3ee5a7fe592b2d04bb32c95e51901: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The migration moves leftovers; it never deletes. Only untracked, unignored files under the folders the old links pointed at (`config/ghostty`, `config/tmux`, `config/herdr-app/mods/copy`, `config/herdr-app/mods/leader`), only after the copy in the real folder is verified identical, into the same printed backup folder, and it prints what it moved. Tracked files are never touched; list them with git, not globs.
- A rerun on an already migrated machine moves leftovers too, and with none says nothing to do.
- Before migration, the spelling check must not fail on these folders. Prefer the narrowest rule: tell typos to skip `config/tmux/plugins/**` with a comment, rather than restoring nested ignore files. If you find a better one-line signal for the owner, propose it in the report instead of building it.
- Herdr stays open throughout, as before; no change to the atomic exchange.

## Scope and boundaries
- Allowed paths: `scripts/config-files.sh`, `scripts/test-herdr-symlink.py`, `docs/config-links.md`, `.typos.toml`, AGENTS.md. Tell the coordinator before touching anything else.
- Never run `task dot:migrate-links`, `dot:symlink`, install or sync against the real HOME, and never move, link or delete anything under the real `~/.config` or the main checkout. Scratch HOME and disposable checkouts only.
- Public repo: no user name, host name, mount path or key path in tracked files.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-6el.23 devserve up`; otherwise use the launch owner dotfiles-leftovers. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-6el.23/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Every acceptance line in dot-6el.23 holds in scratch tests; `python3 scripts/test-herdr-symlink.py` and `task ci:run` pass; and, as a read-only proof against the real case, `typos --config <worktree>/.typos.toml --format brief ~/dev/dotfiles` exits 0. The report states exactly what the owner will see moved when he runs the migration.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
