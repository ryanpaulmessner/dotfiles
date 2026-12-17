# Brief: dot-kqg

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-receipt on feat/dot-kqg-merge-guard-single-approval-record. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-kqg --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-kqg question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. Do not build it.
- Write your report to ~/dev/dotfiles/builds/dot-kqg/report.md, not inside this worktree. Then run `hc send t16s "[dot-kqg report] ~/dev/dotfiles/builds/dot-kqg/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The merge guard decides from one command: it allows a pull request merge only when the installed `docket pull show URL --json` returns the exact approved answer for that pull request at the pinned commit, and refuses on everything else (ticket dot-kqg).

## Read first
- `docket show dot-kqg`; AGENTS.md "Claude shell hook" (merge rules).
- The contract, read-only: `~/dev/utils/docket-approvalcutover/docs/specs/pull-approval.md`, section "Contract for the guards". That worktree is another build's; read it, never write there. If the file is gone, try `git -C ~/dev/utils/docket show origin/main:docs/specs/pull-approval.md`.
- `agents/claude-hooks/merge-approval.py` and `test_merge_approval.py` as dot-la3 left them: `require_approval` reads the head with `gh pr view` and calls `require_record(url, head, cwd)`, which reads `docket question ls --json`. `target` parses the command and requires one literal `--match-head-commit`; `checkout` resolves the configured checkout by GitHub origin; `checker` is what `block-dangerous-shell.sh` calls.
- The installed docket on this machine does NOT have the new command output yet: `docket pull show URL --json` currently prints an older shape. Do not judge the contract by running it; use the spec.

## Tickets
dot-kqg. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seam: the shell guard fed PreToolUse JSON as the existing merge tests do, with scratch Git repos, a scratch docket config and a fake `docket` first on PATH that prints a fixture and exits with a chosen status. Red first: fake docket prints the exact five-key approved object for the URL and pin, while no question record exists: merge must be allowed (today it is refused). Then one refusal test per line of the contract: approved false; head different from the pin; head null; pull URL different; version not integer 1; reason different; a sixth key; a missing key; duplicate key; two JSON objects; trailing text; the old nested verdict shape; empty stdout; nonzero exit with and without stderr; timeout; docket missing; missing, duplicate or malformed pin; `--auto`; a watch-only repo.
- Strip inherited `GIT_*` variables from every scratch Git subprocess.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3cd6502af8006b1ba0ddb3fa896cdefcb47a3e86: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Owner decision in docket (docket-q-88a102cd1dc3aebb): one approval record, written only by the docket window; guards judge by `docket pull show` alone.
- The only allow is exit 0 with exactly one JSON object with exactly the five keys and exact values in the contract; compare `head` to the single literal `--match-head-commit` argument. Detect duplicate keys (parse with an object-pairs hook) and reject any non-whitespace outside the one object.
- No fallback of any kind: remove the reading of approval questions and the guard's own `gh pr view` head and state read (docket now checks live URL, OPEN and head). If you believe the guard must still call gh for something, say why in the report instead of keeping it silently.
- Run docket in the uniquely resolved configured checkout (existing `checkout`), with a timeout, without inherited `GIT_*`.
- Keep: one literal pin required, `--auto` refused, a merge inside a shell string refused, the switch file, and the rule that the command runs alone. Every refusal says what to do next; for a not-approved answer: the owner must approve on docket's Pull requests screen, never ask him in chat.
- Keep the lookup in one small function with a narrow signature, as dot-la3 did.

## Scope and boundaries
- `agents/claude-hooks/merge-approval.py`, `test_merge_approval.py`, and the merge paragraphs in AGENTS.md, `agents/dev-root/AGENTS.md` and `agents/README.md` where they describe where approval comes from.
- A sibling build (dot-inp, interpreter and Python version checks) is in flight and touches the hook entry scripts and `scripts/claude-hooks.py`. Stay out of those files and out of `block-dangerous-shell.sh`; if you need a change there, ask first.
- Do not run `gh pr merge` for real, do not call GitHub from tests, do not touch docket or its worktrees, the skills repo or `~/.claude/settings.json`. Do not run `task claude:hooks`, `task dot:symlink`, install or sync.
- This guard is live from the main checkout the moment it merges, for merges in every repo on this machine. The coordinator holds the merge until docket's side is installed; say in the report anything that affects that order, including what happens to a merge attempted while the installed docket still prints the old shape (it must refuse cleanly).
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-kqg devserve up`; otherwise use the launch owner dotfiles-receipt. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-kqg/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- The ticket's first three acceptance boxes hold (the fourth is run by the docket coordinator after install).
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree.
- The report quotes the guard's actual refusal for approved false, for the old output shape and for a head that differs from the pin, shows the allowed case, and says what was not verified (the real new docket command, a real merge).
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
