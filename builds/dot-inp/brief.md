# Brief: dot-inp

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-python on fix/dot-inp-guards-need-python-314. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-inp --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-inp question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. Do not build it.
- Write your report to ~/dev/dotfiles/builds/dot-inp/report.md, not inside this worktree. Then run `hc send t16s "[dot-inp report] ~/dev/dotfiles/builds/dot-inp/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
On a machine whose python3 is older than the guards need, the dotfiles install provides a new enough Python and, until it does, the guards and their setup say exactly that instead of crashing and silently refusing every edit (ticket dot-inp).

## Read first
- `docket show dot-inp` including both notes; AGENTS.md "Agent hooks" (guards fail closed; `task claude:hooks`, `task doctor`).
- How the guards are invoked: `agents/claude-hooks.json` (registered commands call `python3 -I ...` and the shell scripts), `block-dangerous-shell.sh` and `block-sensitive-commit.sh` (they call `python3` inside), and `scripts/claude-hooks.py` (it already refuses to register when `jq` or `shfmt` is missing).
- Where Python comes from per platform: `Brewfile` and `taskfiles/brew.yml` (macOS), `taskfiles/asdf.yml`, `.tool-versions` (no python line today), `taskfiles/pacman.yml` and `taskfiles/mise.yml` (Omarchy, which already has Python 3.14 from the system), and the doctor task (find it under `taskfiles/` or `Taskfile.dist.yml`).
- Newer-only features the guards use today: `os.path.ALLOW_MISSING` in `docket-owner.py` `file_write` (Python 3.14 only), `tomllib` (3.11), `str.removeprefix` and `Path.is_relative_to` (3.9).

## Tickets
dot-inp. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`, then `verify-before-claiming`. Seams: (1) `scripts/claude-hooks.py` run as its existing tests run it, with a fake `python3` first on PATH that reports an old version: registration is refused with a message naming the required version and the fix. (2) Each registered hook entry fed PreToolUse or Stop JSON with a fake old `python3` first on PATH: it fails closed with one clear line, not a traceback. (3) The doctor check with old and new fake interpreters.
- No old Python is installed on this machine and you must not install one: use fake `python3` executables in scratch directories for the version probe. Say in the report that no real old interpreter was exercised.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3cd6502af8006b1ba0ddb3fa896cdefcb47a3e86: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Owner's decision (dot-q-cdcf0f120577a9a0, his words: upgrade Python on the target environments): the guards keep requiring Python 3.14. Do not rewrite them for older Python.
- State the minimum (3.14) in one place that the registrar, the doctor check and the hooks' own check all use.
- macOS: the install provides it. Prefer the Brewfile (a `python@3.14` formula) unless reading the repo shows asdf is how this repo provides language runtimes on macOS for tools like this; say which you chose and why. Do not add a python line to the root `.tool-versions` unless you show `task mise:sync` on Omarchy stays harmless.
- The hooks must run the right interpreter even when an older `python3` comes first on PATH (macOS ships one in /usr/bin). Decide how from the repo's conventions and explain it: for example resolving a versioned interpreter name with a clear failure, in one shared place. Whatever you choose must keep working on Omarchy exactly as today.
- When the interpreter is too old or missing: Bash and file guards still refuse (fail closed), and the refusal is one line that says the guards need Python 3.14 and to run the dotfiles install or `task doctor`. `task claude:hooks` refuses to register. `task doctor` reports it as a failed check.

## Scope and boundaries
- `agents/claude-hooks.json`, the hook entry scripts only as far as the version check and interpreter choice need, `scripts/claude-hooks.py`, the doctor check, `Brewfile` or the macOS task, and AGENTS.md (one short paragraph). No behaviour change to what the guards allow or refuse.
- The registered command strings in `agents/claude-hooks.json` are owned by `task claude:hooks`, which matches them exactly: if you change them, say so prominently in the report, because the coordinator must re-register after merge and old entries must be removed, not left beside new ones. Check how `scripts/claude-hooks.py` handles a changed command string.
- Do not run `task claude:hooks`, `task dot:symlink`, `task doctor` against the real home, install or sync; do not touch `~/.claude/settings.json`; do not install or remove any Python. Do not run brew.
- These guards are live from the main checkout for every agent on this machine the moment this merges: Omarchy must behave exactly as before.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-inp devserve up`; otherwise use the launch owner dotfiles-python. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-inp/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.

## Done when
- With a fake old `python3`, registration refuses, the doctor check fails with the fix named, and each guard entry refuses with the one-line message; with the real interpreter everything behaves as today.
- `python3 -B -m unittest discover -s agents/claude-hooks` and `task ci:run` pass in the worktree.
- The report says whether registered command strings changed, gives the exact commands for the owner to run on the Mac to verify and what he should see, and states that nothing was verified on macOS or with a real old Python.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
