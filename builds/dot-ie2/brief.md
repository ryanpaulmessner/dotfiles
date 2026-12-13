# Brief: dot-ie2 — Research: one coordinator per initiative in Herdr

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-coordres on docs/dot-ie2-coordinator-per-initiative. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-ie2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-ie2/report.md, not inside this worktree. Then run `hc send t1 "[dot-ie2 report] /home/rpmessner/dev/dotfiles/builds/dot-ie2/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: fa6e5e8f3c5da786b57aa7616a01f5741f2e2624 (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: this is the dotfiles repo, public on GitHub and live on this machine (the main checkout's files are symlinked into the home folder; your worktree is not live). Read its AGENTS.md first. Gate: `task ci:run`. Conventional commits. Never put a user name, host name, employer name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`, and do not touch the Herdr config folders. No sudo in an agent shell. Test shell, tmux and editor changes in isolation (a scratch HOME, a separate tmux socket): never reload the owner's live shell, tmux server or editor.

## Goal
Answer the ticket's question with facts and a recommendation the owner can accept or reject: should each initiative get its own coordinator in its own Herdr space, and how would questions, Go marks and builds be routed? Read `docket show dot-ie2` in full, and any earlier record under builds/dot-ie2/ if present. Research and a written recommendation only: no code, no config changes, no terminals started beyond read-only commands.

## What changed since the ticket was written (verify each yourself)
- Coordinators already run per repo: docket, skills and form-engine each have one. docket's window routes wake-ups and answers per repo.
- docket pull request 74 (merged 2026-12-13): docket finds a repo's coordinator from live Herdr terminals: the terminal labelled role=coordinator in the repo's main checkout, else the single agent session there, else config. Two candidates in one repo is 'ambiguous' and delivery stops. Read ~/dev/utils/docket/docs/specs/docket.md decisions 22b/22c and its README section.
- So 'per initiative' now means: more than one coordinator inside one repo (per epic), or coordinators for repos not yet on docket (see dot-7zo.17). Say which the ticket really needs.
- Skills ticket sk-d3m (open, unspecced): one command to start a repo's coordinator.

## Find out (read only)
`hc --skill` and `herdr-app --skill`: spaces, labels, parent and child terminals, templates, what survives a restart; how the dispatch and orient skills (~/dev/utils/skills/skills/) assume one coordinator; how docket would have to change to route by epic and what breaks (two writers in one main checkout: ticket files, the sync after merges, the push hook); cost in tokens and attention of N coordinators against one per repo with builds as the parallel unit.

## Output
A note at the path `docket doc path note research coordinator-per-initiative` gives (in this worktree): the options (stay per repo; per epic inside a repo; per repo plus a short-lived lead build for a big epic), what each needs from docket, Herdr and the skills, risks, and your recommendation with the evidence. Sources named for every factual claim. Then draft, in the report, the exact docket question the coordinator should put to the owner (title, ask, options, recommendation). Commit the note.

## Skills
research; writing-for-people; verify-before-claiming.

## Done when
The note is committed, `docket check` and `task ci:run` pass.

## Report back
The recommendation in three sentences, the note's path, the drafted question, commit SHA. Then send the report path.
