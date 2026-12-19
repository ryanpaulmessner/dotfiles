# Brief: dot-xpw

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-owner-records on fix/dot-xpw-owner-records. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-xpw`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-xpw --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-xpw question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-xpw/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-xpw/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-xpw images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-xpw/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-xpw report] ~/dev/dotfiles/builds/dot-xpw/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The Claude and pi guards accept both the current and the coming `docket guard paths --json` answers. With the coming docket (docket-sh3.7) they protect owner records in their new folder, keep protecting the old `.git/docket/...` locations, and never fall back just because the keys changed.


## Read first
- `AGENTS.md` (this repo), especially "Agent hooks", "Claude shell hook" and "Checks".
- Ticket dot-xpw: `docket show dot-xpw` in the main checkout.
- `agents/claude-hooks/docket-owner.py`: `MINIMUM` (line ~33), `facts()`, `read_inventory()` (line ~62; the exact key-set check at line ~70 is what rejects the new answer), and every use of `git_common`, `data` and `data_root` (around lines 95, 566, 748).
- `agents/claude-hooks/test_docket_owner.py`: existing inventory, fallback and file-write fixtures (dot-vu4 added the "top up the live answer with MINIMUM" behaviour; keep it).
- The coming answer, from the sh3.7 build (`~/dev/utils/docket-ownerrecords/crates/docket-cli/src/guard.rs`), with scratch XDG folders:
  - `legacy_git_common`: the same 8 `docket/...` names as today's `git_common`.
  - `owner_records`: `<data_root>/records` (a folder; inside it one folder per repository, `<repo>-<key>/`, holding files named from `owner_record_names`).
  - `owner_record_names`: approvals, build-limit, go, hold, kept, migrated, questions, steps.
  - `checkout`, `data_root`, `data`, `config`, `owner_flags`, `owner_commands`, `owner_ui_send`: unchanged in shape. There is no `git_common` key.
- A built binary of the coming docket: `~/dev/utils/docket-ownerrecords/target/debug/docket`. Read it only; never build, edit or commit in that worktree.


## Tickets
dot-xpw. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd`, red first, at `read_inventory`/`file_write` with a stand-in `docket` on PATH, as the existing inventory tests do:
1. A new-schema answer is accepted, with no fallback: a write into `<owner_records>/<repo>-<key>/go` (and a nested file) is refused, a write to a legacy `<git common>/docket/go` is still refused, and an ordinary file (README.md) passes.
2. An old-schema answer behaves exactly as today (the existing tests stay green unchanged).
3. Rejected answers fall back: both `git_common` and `legacy_git_common` present, a missing key, an extra unknown key, an `owner_records` that isn't `<data_root>/records`, or bad `owner_record_names` values.
4. Fallback (docket missing) refuses a write under `<data_root>/records/...`.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 850674c677cac3b3d6ee4e686cca6a7265342f12: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Accept exactly two key sets: today's, or the new one (`legacy_git_common`, `owner_records`, `owner_record_names` in place of `git_common`). Anything else is a QueryFailure, as now.
- Normalise internally so the rest of the guard keeps one shape: treat `legacy_git_common` as `git_common` (topped up with MINIMUM as today).
- Check `owner_records` equals `data_root / 'records'` the way `config` and `data_root` are checked now; validate `owner_record_names` with the same name pattern as other lists.
- Protect the whole `owner_records` folder against file writes (anything under it), not only the listed names: docket owns everything in it.
- Add `records` to `MINIMUM['data']`, so the fallback protects `<data_root>/records`. Leave `owner_commands` and other MINIMUM lists unchanged.
- Loosen nothing. The owner's fallback rule (question dot-q-dc299288709bc930) stays: on fallback, protect the built-in list and refuse docket commands and merges.


## Scope and boundaries
- Allowed: `agents/claude-hooks/docket-owner.py`, `agents/claude-hooks/test_docket_owner.py`, and the AGENTS.md "Claude shell hook" sentence about what the guards protect, if it needs the new folder named.
- Off limits: live `~/.claude/settings.json`, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, the docket repo and its worktrees (read only), the skills repo (house-guard is sk-em2), other guard scripts.
- No sibling builds in this repo.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-xpw devserve up`; otherwise use the launch owner dotfiles-owner-records. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-xpw/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
- Tests from all four seams exist, failed before the change and pass after.
- Report, as evidence: with `~/dev/utils/docket-ownerrecords/target/debug/docket` first on PATH and scratch XDG folders, the guard reads the inventory without falling back, and a file write into the records folder is refused.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-xpw --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-owner-records. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
