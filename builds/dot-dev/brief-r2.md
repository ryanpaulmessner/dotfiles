# Brief: dot-dev — Revisit: should a runner read the factory blueprint now?

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-runner on docs/dot-dev-runner-revisit. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-dev question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-dev/report-r2.md, not inside this worktree. Then run `hc send t1 "[dot-dev report] /home/rpmessner/dev/dotfiles/builds/dot-dev/report-r2.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: fa6e5e8f3c5da786b57aa7616a01f5741f2e2624 (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: this is the dotfiles repo, public on GitHub and live on this machine (the main checkout's files are symlinked into the home folder; your worktree is not live). Read its AGENTS.md first. Gate: `task ci:run`. Conventional commits. Never put a user name, host name, employer name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`, and do not touch the Herdr config folders. No sudo in an agent shell. Test shell, tmux and editor changes in isolation (a scratch HOME, a separate tmux socket): never reload the owner's live shell, tmux server or editor.

## Goal
The owner set Go on dot-dev again. Earlier today he chose (question 'Factory blueprint: what happens next?'): fix the draft's disagreements, keep it a description the coordinator follows by hand, and "revisit a runner after wake-ups and the build limit exist". Both now exist. Tell him, with evidence, whether a runner is worth building now, and what the first slice would be. Research and a written proposal only: no code, no config changes.

## Read first
`docket show dot-dev`; builds/dot-dev/report.md and blueprint-draft.yaml (the earlier decision draft and the blueprint: build on them, do not redo them); the three answered questions that mention dot-dev under questions/; ~/dev/utils/docket/docs/specs/docket.md and README for what exists now: Go marks in the git folder with `ready --go` and `ready --unmarked`, build limit and `capacity`, wake-ups and catch-up to a repo's coordinator found from live Herdr terminals (decisions 22b/22c), stale-claim readiness, the Go tab. Skills tickets sk-bmf (dispatch starts approved work from the go queue within the build limit) and sk-d3m (one command starts a coordinator): read their current state in ~/dev/utils/skills.

## Constraints to weigh
- 'Herdr runs, docket records': docket holds the record and may read Herdr; live process control is Herdr's; what connects them is glue in the skills. A runner inside docket that launches builds would cross that line: say so and weigh it.
- Go marks are the owner's permission to start; a runner must never start unmarked work, exceed the build limit, publish, or merge.
- Evidence of what goes wrong by hand today: the docket build records of 2026-12-13 (~/dev/utils/docket/builds/*/report*.md and builds/docket-dnc.11/loop.md) and the skills lessons. Count real failure kinds (missed wake-up, dead coordinator address, stale claim, id collision from tickets filed on branches, merges of stacked branches); say which a runner would have prevented and which it would not.

## Output
A note at the path `docket doc path note research runner-revisit` gives (in this worktree): what has changed since the earlier decision, two or three options (for example: no runner, finish sk-bmf and sk-d3m; a `docket next`-style command that only prints what should start and why, with launching left to a skills script; a skills-side loop that reads the blueprint and launches within the limit), each with what it takes, what it removes from the coordinator's hands, and its risk; your recommendation; a first slice small enough to try in one repo. If a state machine is involved, show its table. Then draft, in the report, the docket question for the owner. Commit the note.

## Skills
research; principles (state-machine-skeleton); writing-for-people; verify-before-claiming.

## Done when
The note is committed, `docket check` and `task ci:run` pass.

## Report back
The recommendation in three sentences, the note's path, the drafted question, commit SHA. Then send the report path.
