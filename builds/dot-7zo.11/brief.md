# Brief: dot-7zo.11, dot-7zo.12 — editor variables and dead tmux helpers

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dot-shell-cleanup on feat/dot-7zo.11-shell-cleanup. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- Use foreman only for offline ticket and document verbs. Never run its service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-7zo.11 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-7zo.11/report.md, not inside this worktree. Then run `hc send t1 "[dot-7zo.11 report] /home/rpmessner/dev/dotfiles/builds/dot-7zo.11/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The three Elixir editor variables open Neovim at file and line in Herdr, in tmux and outside both; and the dead tmux helpers, sesh config, `muxconfig` alias, `coord` function and airmux coordinator layout are gone, with tmux otherwise unchanged.

## Read first
The worktree's AGENTS.md; docs/specs/herdr-workspace.md decisions 9 to 12; both tickets; `hc --skill` and `herdr-app --skill` for how to open a pane, float or tab.

## Tickets
dot-7zo.11, dot-7zo.12. Read each with `foreman show <id>`. Do not edit ticket files in this worktree; the coordinator has marked them in progress and closes them after verification. Report discovered work rather than creating tickets.

## Skills
- `tdd`: none; shell config. Verify by running the commands in real shells.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8a61801950d335aaad61492d61a5c1066df34169: Standards then Spec (the tickets above). Run the axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Which Herdr surface (pane, float or tab) the editor opens in is yours to choose by trying them.
- tmux, its config and its plugins stay, apart from the `tat` binding.

## Scope and boundaries
Dotfiles shell, alias and tmux config files only. The live shell reads the main checkout through symlinks, not this worktree: test your versions by sourcing the worktree's files in a fresh `zsh -f` or by pointing a throwaway ZDOTDIR at them; do not relink /home/rpmessner/.zshrc. You are inside a Herdr terminal, so you can test the Herdr case yourself; you may open and close a Herdr pane or float you created for that test. For the tmux case start a detached throwaway tmux server on its own socket (`tmux -L <name>`) and kill only that server. Do not touch Herdr config folders (another ticket) or the package lists.

## Browser checks
None: this work has no web page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
Every acceptance box on both tickets holds, with the baseline for dot-7zo.11 recorded first; `zsh -ic 'echo ok'` equivalent passes against the worktree's files; `task ci:run` passes in the worktree.

## Report back
At the standing-rules report path: what changed, evidence for each acceptance line, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Say plainly what you could not verify. Then send the report path as specified above.
