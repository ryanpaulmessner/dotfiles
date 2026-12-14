# Brief: dot-6el.16

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-nvimup on chore/dot-6el.16-nvim-upgrade-pass. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-6el.16 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-6el.16/report.md, not inside this worktree. Then run `hc send t16s "[dot-6el.16 report] ~/dev/dotfiles/builds/dot-6el.16/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Every remaining Neovim plugin pin in `config/nvim/lazy-lock.json` is brought forward in one tested change, with each breaking change handled and listed (ticket dot-6el.16).

## Read first
- `docket show dot-6el.16`; AGENTS.md (Omarchy notes on `task nvim:restore` and the lock file).
- The research: `~/dev/dotfiles/builds/dot-6el.3/report.md` (upgrade notes for the Markdown renderer, Blink and Avante).
- How the two earlier Neovim builds tested without touching the live editor: `~/dev/dotfiles/builds/dot-6el.15/report.md` and `~/dev/dotfiles/builds/dot-6el.20/report-r2.md` (scratch HOME and XDG folders, disposable lock, `scripts/nvim-check-lock.lua`).
- master now has 60 pins: dot-6el.15 removed nine plugins and dot-6el.20 removed three extras and added `excluded_servers` in `config/nvim/lua/config/lsp.lua`.

## Tickets
dot-6el.16. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `verify-before-claiming`. Seam: headless Neovim under a disposable HOME with the worktree's config. Record the before state first (startup messages, plugin count, `:checkhealth` findings) so every after-result has a baseline.
- Probe, do not guess: for each plugin with a breaking change, read its changelog or source at the new commit and confirm the option or API in a headless session before editing config.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 0a1ecf5bbdc802f64a4d6527ab8229d56373d312: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- One change moves all pins. If a plugin cannot be made to work, hold it at its old pin and say why in the report.
- Keep Avante working with Ollama. Blink moves to version 2 if it can be made to work. Fix the Markdown renderer's removed option.
- No plugin is added or removed and no keymap changes, except what a breaking change forces; list every such edit.
- The owner's live editor had drifted forward on nine pins and had gruvbox.nvim installed locally before the coordinator discarded that drift; do not add gruvbox, but say in the report if you see why it appeared.

## Scope and boundaries
- Allowed paths: `config/nvim/**`, `KEYBINDINGS.md` only if a mapping is forced to change. Tell the coordinator before touching anything else.
- Never run Neovim against the real HOME, never run `task nvim:restore`, `task dot:symlink`, install or sync, and never write to the main checkout's `config/nvim`. The live editor links to the main checkout.
- Public repo: no user name, host name, mount path or key path in tracked files.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-6el.16 devserve up`; otherwise use the launch owner dotfiles-nvimup. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-6el.16/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
Under a scratch HOME on the mise Neovim: restore matches the new lock; startup has no messages or errors; for a file of each main language in use (Elixir, Lua, TypeScript, Python, Markdown, shell) the language server attaches or the report says why not; completion returns items; the Markdown renderer draws; Avante's Ollama provider is configured; the `:checkhealth` findings are compared before and after. The report lists each pin moved, each breaking change and its fix, and each pin held back. `task ci:run` passes.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
