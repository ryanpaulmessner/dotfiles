# Brief: dot-9zk

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-pi-settings on feat/dot-9zk-pi-settings. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-9zk`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-9zk --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-9zk question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-9zk/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-9zk/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-9zk images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-9zk/report-r2.md, not inside this worktree. Then run `hc send t2j8 "[dot-9zk report] ~/dev/dotfiles/builds/dot-9zk/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Pi's harness settings (default model and provider, theme, startup and changelog display) live in dotfiles. A task merges them into `~/.pi/agent/settings.json` without touching the keys Pi or other tickets own, and `task doctor` reports drift.


## This round
Review finding (Important). My brief chose the wrong place for the fragment.

`config/pi/settings.json` sits in `config/`, and `task dot:symlink`'s folder loop (`taskfiles/dotfiles.yml`, `for folder in ./config/*`) links every folder there that isn't skipped to `~/.config/<name>`. `pi` isn't on the skip list, so the next symlink run would create a `~/.config/pi` link to this repo folder. That's a live change nobody asked for, and Pi reads `~/.pi/agent`, not `~/.config/pi`.

Fix:
1. Move the fragment out of `config/` to a folder no link step touches. Check what `task dot:symlink` does with `agents/` before choosing; `agents/pi/settings.json` is fine if nothing links it. Update `scripts/pi-settings.py` (`FRAGMENT`), its tests, and the AGENTS.md and README lines.
2. Show in the report that `task dot:plan` (a read-only preview) on the branch lists no new link for the fragment's folder.
3. Seam 3's red phase only failed on the missing script. Add the one assertion that proves the no-rewrite rule: break it on purpose (always save), show the test fails, and restore.
4. Gates as before (`ci:run`, `ci:fmt:check`), then commit on the same branch.

The rest is accepted, including the read-then-replace race you noted (install, sync or manual runs only).

Write this round's report to `builds/dot-9zk/report-r2.md`.

## Read first
- `AGENTS.md` (this repo): "These files are live", "Agent hooks" (how `task claude:hooks` merges a tracked fragment and owns only its own entries), and "Checks".
- Ticket dot-9zk: `docket show dot-9zk` in the main checkout, including its notes (skills map sk-52z).
- The pattern to copy: `Taskfile.dist.yml` `claude:hooks`, `scripts/claude-hooks.py`, `scripts/test_claude_hooks.py`, and the hook-registration drift check in `task doctor` (`Taskfile.dist.yml`). The `install` and `sync` lists in `taskfiles/dotfiles.yml` call `:claude:hooks`.
- Today's live file, read only. Never write it in this build. Its keys:
  - Owned by this ticket: `defaultModel` `gpt-6-astra`, `defaultProvider` `openai-codex`, `theme` `omarchy-system`, `quietStartup` true, `collapseChangelog` true.
  - `packages`: owned by dot-wzh, which is held on the skills Pi spec. Leave it alone.
  - `lastChangelogVersion`, `extensionChangelogVersions`: Pi's own state. Never track these.
  - The file is mode 0600.


## Tickets
dot-9zk. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the merge script's command-line seam, with a temporary HOME (never the real one), red first:
1. No settings file yet: the task creates it, holding only the owned keys, at mode 0600.
2. An existing file with `packages`, Pi's changelog state and an unknown key: the owned keys are set and everything else is kept byte-for-byte in value.
3. The values already match: the file is not rewritten (unchanged mtime and contents).
4. Invalid JSON, or a non-object, in the live file: the script refuses with a clear message and leaves the file unchanged.
5. Doctor: matching values pass; a changed owned value is reported as drift naming the key; packages and state never count as drift.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 5d951edae7ca741b138e67df22bc1b4350d35c4b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Tracked fragment: `config/pi/settings.json` holding only the five owned keys, with today's values. Merge script: `scripts/pi-settings.py`, with tests in `scripts/test_pi_settings.py`, run like `claude-hooks.py`.
- New `task pi:settings` in `Taskfile.dist.yml`, added to `dot:install` and `dot:sync` after `:claude:hooks`. Doctor gets a "Pi settings" section.
- Write atomically, keeping mode 0600, and touch nothing outside `~/.pi/agent/settings.json`. Skip with one line when `~/.pi/agent` doesn't exist, meaning Pi isn't installed.
- No untracked local override file yet: no machine-specific value is known. Say so in the report.
- Add the new test to `ci:run` the way `claude-hooks:test` is added.


## Scope and boundaries
- Allowed: `config/pi/settings.json`, `scripts/pi-settings.py`, `scripts/test_pi_settings.py`, `Taskfile.dist.yml`, `taskfiles/dotfiles.yml`, `taskfiles/ci.yml`, and one AGENTS.md and README line each.
- Off limits: the live `~/.pi/agent/settings.json` (don't run `task pi:settings` against the real HOME), the `packages` key, `task dot:symlink`/`install`/`sync`, the skills repo and the guards.
- No sibling builds in this repo touch these files. dot-dci (guard) may run alongside.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-9zk devserve up`; otherwise use the launch owner dotfiles-pi-settings. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-9zk/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- Tests for all five seams exist and failed before the change.
- A dry run against a copy of today's live file, with a temporary HOME, shows no change to any value.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
  2. `nice -n 19 task --concurrency 4 ci:fmt:check` → passes
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-9zk --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-pi-settings. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
