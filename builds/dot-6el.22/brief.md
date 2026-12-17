# Brief: dot-6el.22

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-spellrecords on fix/dot-6el.22-spelling-skip-records. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-6el.22 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-6el.22/report.md, not inside this worktree. Then run `hc send t16s "[dot-6el.22 report] ~/dev/dotfiles/builds/dot-6el.22/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`task ci:run` passes in a checkout that contains docket question and step records, so the coordinator can publish the main checkout's unpublished records (ticket dot-6el.22).

## Read first
- `docket show dot-6el.22`.
- The typos config at the repo root (`[files] extend-exclude` already lists `tickets/**` and `builds/**`; `extend-ignore-re` already ignores question ids) and `taskfiles/ci.yml` (`ci:spelling:lint`).
- Read only, as the failing input: `~/dev/dotfiles/questions/` and `~/dev/dotfiles/steps/` (untracked there; do not edit or copy their contents into tracked files).

## Tickets
dot-6el.22. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- Seam: `typos` run from a checkout root. Red first: run `typos` with the repo config against the main checkout's `questions/`, `steps/` and `notes/` folders (for example `typos --config <worktree config> ~/dev/dotfiles/questions ~/dev/dotfiles/steps ~/dev/dotfiles/notes`) and record what it reports. Green: the same command reports nothing for questions and steps.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 16e10d002aed2370fd4f0031a2f3f53bd8bf986e: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Exclude `questions/**` and `steps/**` in `[files] extend-exclude`, with a one-line comment in the style of the existing ones. Owner answers are quoted verbatim, so word-level ignores are the wrong tool.
- The ticket's third acceptance line is out of date: tickets and builds are already excluded on master. Leave that as it is.
- If `notes/` also fails, do not exclude it: report the exact findings and the coordinator will decide.

## Scope and boundaries
- Allowed paths: the typos config file and, only if needed, AGENTS.md's Checks section. Tell the coordinator before touching anything else.
- Public repo: no user name, host name, mount path or key path in tracked files.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-6el.22 devserve up`; otherwise use the launch owner dotfiles-spellrecords. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-6el.22/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
The red and green runs are in the report with their output; `task ci:run` passes in the worktree; the report lists anything else in the main checkout's untracked records that would still fail the spelling check.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
