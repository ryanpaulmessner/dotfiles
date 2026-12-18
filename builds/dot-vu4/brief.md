# Brief: dot-vu4

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j8. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-fallback on fix/dot-vu4-guard-fallback. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=dot-vu4`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-vu4 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j8 "[dot-vu4 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/dotfiles/builds/dot-vu4/evidence/design-pack.md (and any extra views under ~/dev/dotfiles/builds/dot-vu4/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j8 "[dot-vu4 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/dotfiles/builds/dot-vu4/report.md, not inside this worktree. Then run `hc send t2j8 "[dot-vu4 report] ~/dev/dotfiles/builds/dot-vu4/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When `docket guard paths --json` cannot be read, the guards' built-in fallback protects every docket record the live answer protects today, and the merge guard is proven to accept a signed (v2) approval receipt unchanged.


## Read first
- `AGENTS.md` (this repo), especially "Agent hooks", "Claude shell hook" and "Checks".
- Ticket dot-vu4: `docket show dot-vu4` in the main checkout.
- `agents/claude-hooks/docket-owner.py`: `MINIMUM` (line ~32), `facts()`, `inventory()`, and where `data`, `git_common` and `checkout` are used (around lines 94, 448-452, 565, 746-747, 770).
- `agents/claude-hooks/test_docket_owner.py` and `agents/claude-hooks/test_merge_approval.py` (existing fallback, `approved_at` and invalid-field cases show the fixture style).
- `builds/dot-b7j/` (the change that introduced the fallback) and question dot-q-dc299288709bc930 (`docket question show dot-q-dc299288709bc930 --json`): the owner's fallback rule.
- Live answer the coordinator read on 2026-12-18 (docket 0.1.0):
  `git_common`: docket/approvals, docket/build-limit, docket/go, docket/hold, docket/kept, docket/migrated, docket/questions, docket/steps.
  `data`: approvals, pulls, remote, requests.json, sent-back, signed-approval.
  `checkout`: questions, steps.


## Tickets
dot-vu4. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at two seams, red first:
1. The guard's fallback path (docket hidden or failing, as existing fallback tests do): a write into each newly added `data` entry under the data root and each newly added `git_common` entry in Git's common directory is refused; an ordinary file (e.g. README.md) still passes.
2. `merge-approval.py` driven by a stand-in `docket pull show` whose verdict is the same six-key shape but comes from a v2 (signed) receipt: the merge with the matching head pin is allowed; a wrong pin is still refused. If the verdict shape for v2 cannot be determined from docket's own code or tests (`~/dev/utils/docket`, docket-vbl / PR 352), ask the coordinator rather than guessing.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against a89237c27793f1c8417608f82f68846a6ef2e449: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Add to `MINIMUM['data']`: signed-approval, pulls, remote, requests.json, sent-back. Add to `MINIMUM['git_common']`: docket/kept, docket/questions, docket/steps.
- Leave `MINIMUM['owner_commands']` unchanged: in the fallback every docket command is already refused (line ~448), so `pull unpair` would add nothing.
- Keep the owner's fallback rule (dot-q-dc299288709bc930): with docket unavailable, protect the built-in list, let other edits through, refuse docket commands and merges. Only widen the list; loosen nothing.
- Behaviour while docket answers stays as is (the live list wins).


## Scope and boundaries
- Allowed: `agents/claude-hooks/docket-owner.py`, `agents/claude-hooks/test_docket_owner.py`, `agents/claude-hooks/test_merge_approval.py`, and a matching one-line AGENTS.md mention only if an existing sentence lists the fallback entries.
- Off limits: live `~/.claude/settings.json`, `task claude:hooks`, `task dot:symlink`/`install`/`sync`, docket's repo, other guard scripts.
- No sibling builds in this repo.


## Browser checks
None

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-vu4 devserve up`; otherwise use the launch owner dotfiles-fallback. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-vu4/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes


## Done when
Coordinator marks this brief `Small`.
- Tests from both seams exist, failed before the change and pass after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- No stray files left by the gates (`git status --short` clean after commit).
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-vu4 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-fallback. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
