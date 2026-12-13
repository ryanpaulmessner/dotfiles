# Brief: dot-7zo.14 — Omarchy package task installs Herdr

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dot-herdr-package on feat/dot-7zo.14-herdr-package. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- Use foreman only for offline ticket and document verbs. Never run its service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-7zo.14 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-7zo.14/report.md, not inside this worktree. Then run `hc send t1 "[dot-7zo.14 report] /home/rpmessner/dev/dotfiles/builds/dot-7zo.14/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The Omarchy package list installs `herdr-app` and `herdr-core`; no other platform's list does; a machine that already has Herdr installed another way is left alone.

## Read first
The worktree's AGENTS.md; docs/specs/herdr-workspace.md decision 7; the ticket; taskfiles/pacman.yml and how the other package lists are structured.

## Tickets
dot-7zo.14. Read each with `foreman show <id>`. Do not edit ticket files in this worktree; the coordinator has marked them in progress and closes them after verification. Report discovered work rather than creating tickets.

## Skills
- `tdd`: none; task files. Verify by running the task.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8a61801950d335aaad61492d61a5c1066df34169: Standards then Spec (the tickets above). Run the axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The curl installer is not used.
- This machine's Herdr was installed by the curl installer and must stay exactly as it is.

## Scope and boundaries
Package list and package task files only. Before running the package task for the acceptance check, read what it will do and confirm it cannot replace, upgrade, stop or restart Herdr or herdr-core, and that it needs no sudo prompt you cannot answer; if it would install or upgrade anything else on this machine or needs sudo, do not run it: ask the coordinator. Check where the packages come from (official repo or AUR) with a read-only query and say so in the report.

## Browser checks
None: this work has no web page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
Every acceptance box on the ticket holds, with `herdr-app --version` and the herdr-core process start time recorded before and after; `task ci:run` passes in the worktree.

## Report back
At the standing-rules report path: what changed, evidence for each acceptance line, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Say plainly what you could not verify. Then send the report path as specified above.
