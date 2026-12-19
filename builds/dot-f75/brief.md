# Brief: dot-f75

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-home-path on chore/dot-f75-home-path. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-f75`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-f75 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-f75 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-f75/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-f75/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-f75 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-f75/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-f75 report] ~/dev/dotfiles/builds/dot-f75/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
No tracked file in dotfiles contains an absolute home path such as `/home/<name>/` or `/Users/<name>/`, and a check in `task ci:run` fails a commit that adds one.


## Read first
- `AGENTS.md` (this repo): "These files are live" (the repo is public; keep user names and mount paths out of tracked files) and "Checks".
- Ticket dot-f75: `docket show dot-f75` in the main checkout.
- `.gitleaks.toml` and `.gitleaksignore`, and the gitleaks step in `lefthook.yml` and `taskfiles/ci.yml`.
- Skills' matching ticket sk-3du (`docket show sk-3du` in `~/dev/utils/skills`) for the rule they chose, so both repos match.


## Tickets
dot-f75. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the check's command-line seam, red first:
1. A staged file containing `/home/<name>/dev/x` or `/Users/<name>/x` makes the check fail and name the file and line.
2. `~/dev/x`, `$HOME/dev/x`, `/home/` alone, `/usr/share`, and `/tmp/claude-1000/...` pass.
3. After the rewrite, the check passes on the whole tree: `git grep -lE '/(home|Users)/[a-z][a-z0-9_-]*/'` finds only the check's own fixtures, if any.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 0fef04896e54f627a52667816a54de5677e6f86b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Rewrite the home prefix to `~` in every tracked hit, under `builds/`, `docs/`, `tickets/`, `notes/` or anywhere else, in one commit separate from the check.
- The check matches the general pattern, never a specific user name.
- Prefer a gitleaks rule in `.gitleaks.toml` (it already runs on staged files and in CI). If gitleaks can't express it cleanly, add a small script run by `ci:run`.
- Leave Git history alone.


## Scope and boundaries
- Allowed: tracked files containing the path (rewrite only that prefix), `.gitleaks.toml`, a new check script and its test under `scripts/` if needed, and `taskfiles/ci.yml`.
- Off limits: Git history, live `~/.claude` and `~/.pi`, `task dot:symlink`/`install`/`sync`, the skills repo.
- Sibling build running in this repo: dot-djo (`agents/claude-hooks/docket-owner.py` and its test). Stay out of those files unless they contain a hit.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-f75 devserve up`; otherwise use the launch owner dotfiles-home-path. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-f75/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests for seams 1 and 2 exist, and seam 1 failed before the check existed.
- The grep in seam 3 is clean.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-f75 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-home-path. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
