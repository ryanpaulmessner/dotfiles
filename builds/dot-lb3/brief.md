# Brief: dot-lb3

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-macrust on fix/dot-lb3-macos-rust-install. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=dot-lb3 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-lb3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-lb3/report.md, not inside this worktree. Then run `hc send t16s "[dot-lb3 report] ~/dev/dotfiles/builds/dot-lb3/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
On macOS the Rust install task gives a Rust new enough for docket (1.100 or later) and no longer stops with 'no latest version found' (ticket dot-lb3).

## Read first
- `docket show dot-lb3`; AGENTS.md (platforms: Omarchy uses mise, macOS uses asdf).
- `taskfiles/rust.yml` (`install` runs `asdf install rust latest` and `asdf set -u rust latest`), where `rust:` is included in `Taskfile.dist.yml`, and which install or sync tasks call it on macOS. `.tool-versions` at the repo root has no rust line.
- What happened on the owner's Mac on 2026-12-15: rustc was an asdf shim at 1.97.1, pinned by the home-level `.tool-versions`. `asdf install rust latest` failed with `error installing version: no latest version found`. `asdf install rust 1.100.1` worked (the plugin runs rustup's installer with the named version). rustup 1.29.0 is also present there.
- The asdf Rust plugin's source (asdf-community/asdf-rust on GitHub: `bin/list-all`, `bin/latest-stable` if present, `bin/install`) and asdf's own rule for resolving `latest`. Read them to explain the failure rather than guess; a likely suspect is the plugin's version listing depending on an unauthenticated GitHub API call or an outdated plugin checkout.

## Tickets
dot-lb3. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `diagnosing-bugs` first: explain why `latest` resolved to nothing from the plugin and asdf sources. You cannot reproduce on this Omarchy machine (no asdf Rust here; do not install asdf or change the machine's Rust). Say plainly in the report what is explained from source and what remains unverified.
- If the repo has a test seam for taskfiles (see `task ci:run` and any installer tests), use it; otherwise the check is `task --dry` style inspection plus the owner's run on the Mac.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e7fbbe81c892d50ec73bb98578525922b3e91257: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Do not rely on asdf resolving `latest`. Prefer the smallest robust form you can justify from the plugin source: for example update the plugin before installing and name the channel or version the plugin's installer accepts directly, with a clear failure message if it still cannot install.
- Whatever is installed must satisfy docket's minimum (1.100). If you pin a version, put the pin in one obvious place and say in the report how it gets bumped.
- Omarchy behaviour must not change: this task is asdf only and Omarchy uses mise. Do not add a rust line to the root `.tool-versions` unless you show what `task mise:sync` would then do on Omarchy and that it is harmless; if in doubt, leave `.tool-versions` alone and report the option.
- Leave `tools:install` and `cache` alone.

## Scope and boundaries
- `taskfiles/rust.yml` and, only if needed, the README or installer docs line that describes it.
- Do not run the Rust install task, asdf, rustup or mise installs on this machine. Do not run `task install`, `task sync` or `task dot:symlink`.
- Public repo: no user name, host name or home path in tracked files. Build sessions never push.

## Browser checks
None.
For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-lb3 devserve up`; otherwise use the launch owner dotfiles-macrust. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-lb3/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- The task no longer uses `latest`, and the report explains the original failure from source with links or quoted lines.
- `task ci:run` passes in the worktree.
- The report ends with the exact command the owner should run on the Mac to verify, what he should see, and states clearly that nothing was verified on macOS.
- Work committed on the branch in conventional commits; report path sent to the coordinator with `hc send`.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
