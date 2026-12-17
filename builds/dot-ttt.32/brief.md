# Brief: dot-ttt.32 — Routine backup, scheduled and verified

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-backup on feat/dot-ttt.32-routine-backup. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-ttt.32 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-ttt.32/report.md, not inside this worktree. Then run `hc send t1 "[dot-ttt.32 report] /home/rpmessner/dev/dotfiles/builds/dot-ttt.32/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: 5f20ebaa59dc2d959ee25144c15e50e65e576a1d (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: this is the dotfiles repo, public on GitHub and live on this machine (its files are symlinked into the home folder). Read its AGENTS.md first. Gate: `task ci:run`. Conventional commits. Never put a user name, host name, drive label, mount path, secret or key path in a tracked file: machine-specific values go in an untracked local file that the tracked code reads. Do not run `task dot:symlink`, `task install` or `task sync`. No sudo is available in an agent shell: anything needing it is written as a step for the owner's terminal.

## Goal
A routine, verified backup the owner can trust: the media drive to both backup drives, the vault's encrypted store mirrored, and the home folder, on a systemd user timer. Read `docket show dot-ttt.32` and the tickets it names (dot-ttt.19, dot-ttt.30) for earlier decisions.

## Hard limits (owner's standing rules)
- You read folder names, sizes and mount information only. Never open, print, hash for display, or copy into a report the contents of personal files. Never unlock, mount or open the vault: only its encrypted store is copied, as files.
- In this build you run dry runs only (the tool's no-change mode) against the real drives, plus real runs against scratch directories you create. The first real run is the owner's, after he has seen the dry-run summary and the exclude list. Nothing is ever deleted from a backup: no delete or mirror-with-delete flags; the job reports what it would delete and stops there.
- Reports and tracked files carry no personal file names: sizes and counts per top-level folder at most, and those go in the question to the owner, not in the repo.

## Questions to the owner (through the coordinator)
- The schedule is already asked: docket question dot-q-74db4d874dd2f8c5. Build the timer so the schedule is one setting; default to nightly 03:30 with catch-up (Persistent) until answered.
- The home exclude list: propose one from top-level folder names and sizes (caches, build outputs, the dev worktrees' target and node_modules folders, container storage, trash, anything already on the backed-up media drive), and send it to the coordinator as a question with sizes, your recommendation, and what stays in. Do not finalise it yourself.
- Anything else that changes what is kept or where: ask.

## Decisions already made
- Tracked in dotfiles: the script(s), the systemd user units, a task to install and enable them, tests. Untracked, in a local config file the script reads (path under the user's config folder; give an example file with placeholder values): drive identities (by filesystem UUID or label, so a wrong drive is never written to), mount points, the vault store's path, the exclude list.
- Each destination is identified before writing: the expected filesystem id must match and a marker file must be present, otherwise that destination is skipped and reported. A missing drive or failed run raises a desktop notification (Omarchy's notifier); success is quiet. Each run writes a short log under the user's state folder: per job, counts and bytes, duration, verification result; keep the last 30.
- Verification: after copying, a checksum-based dry comparison of what was just transferred (or the tool's own verify mode) for each job; say what it does and does not prove.
- Incremental copy with rsync unless you find a clear reason for another tool already installed; no new packages without asking. Additive only.
- A restore drill is part of done, on scratch data in this build (restore one file from a scratch backup, compare); the drill against the real backups is written as steps for the owner.
- Dual boot: the timer exists only in Omarchy; if a drive is not mounted, say so, do not mount with elevated rights.

## Skills
tdd (the script against scratch source and destination trees: identity mismatch, missing drive, exclude list, would-delete report, verification failure, log rotation); verify-before-claiming; code-review (Standards, Spec, Risk: data loss, writing to the wrong drive) against the base.

## Done when
Tests pass; `task ci:run` passes; a dry run against the real drives completes and its summary (counts and sizes only) is in your report for the owner; the units are written but not enabled (enabling is the owner's step after the first real run).

## Report back
What was built, the dry-run summary, what the owner runs for the first real run and to enable the timer, the restore drill, what was not verified, commit SHAs, gate tail. Then send the report path.
