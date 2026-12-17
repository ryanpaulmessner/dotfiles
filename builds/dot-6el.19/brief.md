# Brief: dot-6el.19

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-toolretire on refactor/dot-6el.19-retire-tool-configs. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-6el.19 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-6el.19/report.md, not inside this worktree. Then run `hc send t16s "[dot-6el.19 report] ~/dev/dotfiles/builds/dot-6el.19/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Six optional tool configs that nothing reads are retired or no longer linked on Omarchy, exactly as the owner picked (ticket dot-6el.19).

## Read first
- AGENTS.md; `docket show dot-6el.19`; `builds/dot-6el.12/report.md` in the main checkout (the evidence for each item).
- `taskfiles/dotfiles.yml` link task (skip and replace lists), `.gitignore`, `taskfiles/rust.yml`.

## Tickets
dot-6el.19. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- No TDD seam: removals and one skip list. Prove with the read-only link plan and reference searches.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- All six picks are settled (dot-q-781e67145f24f2c2); do not re-ask them.
- Configs only: no package is installed or removed.
- Carapace and pg_format files stay for macOS; only the Omarchy skip list changes.

## Scope and boundaries
- Nothing live changes from a build: never run `task dot:symlink`, `task install` or `task sync`, never touch `~/.config` or the live Neovim state. Use a scratch HOME/XDG for probes.
- Public repo: no user name, host name, mount path or key path in tracked files. Leave zsh files unformatted.
- Sibling builds running in other `dotfiles-*` worktrees touch `taskfiles/dotfiles.yml` (dot-6el.8 removes wezterm from the Omarchy skip list; dot-6el.9 replaces folder links with `scripts/config-files.sh` and a `dot:plan` task), README, AGENTS.md and `config/nvim` (dot-6el.15 removes plugins). Do not wait for them; keep your edits minimal in shared files so integration is a small conflict.
- If the ticket is not visible in your worktree, read it with `docket show <id>` from ~/dev/dotfiles and copy tickets/<id>.md into your branch as the first commit.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-6el.19 devserve up`; otherwise use the launch owner dotfiles-toolretire. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-6el.19/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Every acceptance line in dot-6el.19 holds with shown output; `task ci:run` passes; one commit per item group, conventional messages ending `(dot-6el.19)`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
