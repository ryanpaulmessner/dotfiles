# Brief: dot-yoq

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-houseprompt on fix/dot-yoq-restore-house-prompt. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-yoq question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-yoq/report.md, not inside this worktree. Then run `hc send t16s "[dot-yoq report] ~/dev/dotfiles/builds/dot-yoq/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
On Omarchy a new zsh shows the owner's house Starship prompt again (config/starship/starship.toml), as it did before pull request 56. The owner reported the prompt as broken; this is a regression fix and it is urgent.

## Read first
- The ticket (`docket show` with your ticket id).
- Commit 4872002 (`git show 4872002 -- zshrc docs/post_install.md`): it made zshrc use Omarchy's stock Starship preset on Omarchy and unset the house selection. That is the change to undo.
- `config/starship/starship.toml` (unchanged, still tracked and linked) and AGENTS.md "These files are live" (leave zsh files unformatted).

## Tickets
dot-yoq. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `diagnosing-bugs` (the cause is known; confirm it) then `verify-before-claiming`. Seam: `zsh -ic` under a scratch HOME that links the worktree's zshrc and config/starship, on this Omarchy machine. Red first: print `$STARSHIP_CONFIG` and `starship prompt` and show it is the stock preset.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d848e8f1ead3ee5a7fe592b2d04bb32c95e51901: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Restore the previous selection exactly: when `~/.config/starship/starship.toml` is readable, export STARSHIP_CONFIG to it, on every platform, with the previous two comment lines. No Omarchy branch, no unsetting.
- Keep everything else from pull request 56 (Ghostty font, Delta and bat colours).
- Correct any sentence in docs/post_install.md or README.md that now says the prompt is Omarchy's stock one.
- Smallest possible diff; do not reformat zshrc.

## Scope and boundaries
- Allowed paths: `zshrc`, `docs/post_install.md`, `README.md` (prompt sentences only). Tell the coordinator before touching anything else.
- zshrc in the MAIN checkout is the owner's live shell config; yours is not. Never edit the main checkout or the real HOME.
- Public repo: no user name, host name, mount path or key path in tracked files.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-yoq devserve up`; otherwise use the launch owner dotfiles-houseprompt. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-yoq/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Under a scratch HOME: `zsh -ic 'echo $STARSHIP_CONFIG'` prints the house path and prints no diagnostics; `starship prompt` output before and after is in the report (before: stock preset; after: the house segments); `zsh -ic 'echo ok'` is clean; `task ci:run` passes.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
