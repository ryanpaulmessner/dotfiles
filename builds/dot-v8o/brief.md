# Brief: dot-v8o — Commit hook: lint configuration changes in docket need the owner's answered question

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-linthook on feat/dot-v8o-lint-config-hook. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-v8o question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-v8o/report.md, not inside this worktree. Then run `hc send t1 "[dot-v8o report] /home/rpmessner/dev/dotfiles/builds/dot-v8o/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: fa6e5e8f3c5da786b57aa7616a01f5741f2e2624 (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: this is the dotfiles repo, public on GitHub and live on this machine. The hooks under agents/claude-hooks are linked into the owner's Claude configuration from the MAIN checkout: your worktree copy is not live, so you can edit and test freely here. Read AGENTS.md and agents/ first. Gate: `task ci:run`. Conventional commits. Never put a user name, host name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`. No sudo.

## Goal
An agent's `git commit` in the docket repo that changes the protected lint configuration is refused by the Claude commit hook, unless the owner has answered a docket confirm question that names that exact change. The owner's words (skills question sk-q-07b27f3d8ee41fc5): approval goes "through docket, like merges".

## Read first
`docket show dot-v8o` (ticket file is in this worktree, uncommitted: commit it first); agents/claude-hooks (the existing commit hooks, how they parse the command, find the repo and are tested: follow that structure and language); the rule and the required test list in /home/rpmessner/dev/utils/docket/builds/docket-dnc.1/report.md, section 'Proposed global commit-hook rule' (apply it as written: staged index against HEAD, protected paths, semantic comparison of lint tables, dependency-only edits pass); how merge approval works today in ~/dev/AGENTS.md and the docket spec (/home/rpmessner/dev/utils/docket/docs/specs/docket.md: confirm questions, `docket question show <id> --json`, who may answer); the docket repo's current protected files to check the path list is still right.

## Decisions already made
- Approval binding: the hook computes a fingerprint of the protected part of the staged change (a SHA-256 over the sorted list of protected paths with their staged blob ids, and for Cargo.toml files the normalised protected tables), and prints it in the refusal with the exact command to ask: a confirm question in the docket repo whose ask contains that fingerprint. The commit is allowed only when a question in the docket repo's main checkout is kind confirm, status answered, answer accept, and its ask contains the fingerprint. Any change to the staged protected content changes the fingerprint and needs a new question.
- Who answered: rely on docket's own owner check for answering; the hook reads the question record through `docket question show --json` from the installed docket on PATH (never a binary or script from the repository being committed). If docket's records cannot tell an owner answer from an agent's, stop and tell the coordinator before building further: that is the weak point and must be stated in the report either way.
- Fail closed: unreadable index, malformed TOML in a protected file, missing docket binary, or any error while deciding means refuse, with a plain message saying why and what to do.
- Scope: only the docket repo (identify it the way the existing hooks identify repos, not by a path with a user name); every other repo and every commit that touches nothing protected passes untouched and fast.
- The pi side (house-guard) is the skills repo's ticket sk-9rl, not yours: structure the decision as one script both could call, and say in the report how to call it.
- Tests: every case in the report's 'Required hook tests' list, through the real hook entry point, in fixture repos built in a temp folder, with a stub `docket` on PATH for the approval cases (accept, decline, wrong fingerprint, open, wrong kind). Measure and report added latency on an ordinary commit.
- Do not weaken or reorder the existing hooks. Ask the coordinator before changing how any existing hook behaves.

## Skills
tdd through the hook entry point; security-audit mindset for bypasses (renames, symlinks, mode changes, `-C` and `--git-dir`, `commit -a`, amend, environment overrides) and list the ones you tried; verify-before-claiming; code-review against the base: Standards, Spec, Risk.

## Done when
The ticket's acceptance holds; all listed cases pass; AGENTS.md hook notes updated; `task ci:run` passes.

## Report back
What changed, the test list with results, bypasses tried, the owner-identity finding, latency, how the pi side should call it, what the owner should try after merge, commit SHAs, gate tail. Then send the path.
