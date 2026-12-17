# Brief: dot-dev

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t16s. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-checklist on docs/dot-dev-checklist-rules. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/dotfiles (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t16s "[dot-dev question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-dev/report-r3.md, not inside this worktree. Then run `hc send t16s "[dot-dev report] ~/dev/dotfiles/builds/dot-dev/report-r3.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`builds/dot-dev/blueprint-draft.yaml` describes the house workflow as the coordinator really runs it. Two of its rules are wrong today: it vetoes parallel builds whose files overlap, and it does not require effective Go for automatic selection. Correct both so the draft can be followed as a checklist.

## Read first
- AGENTS.md in this worktree.
- `notes/2026-12-13-research-runner-revisit.md`, the paragraph beginning "Two draft rules now need correction" and the section "First slice".
- `builds/dot-dev/blueprint-draft.yaml` (lines 16 and 76 to 78 hold the overlap rule), `builds/dot-dev/report.md` for why Open Factory Spec 0.1 `when` text cannot enforce rules.
- `~/dev/utils/skills/skills/dispatch/SKILL.md`, sections "Go queue" and "Run in parallel" (read only): the draft must agree with them.

## Tickets
dot-dev. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/dotfiles.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- No TDD seam: one YAML description file. `writing-for-agents` for the wording.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Owner chose A in dot-q-6ce5f156a051ac2f: the blueprint stays a checklist followed by hand; no runner, no script, no new tooling.
- Drop the file-overlap veto in `x-house.parallel` and in `select`: overlapping builds launch in parallel, each brief names its running siblings, conflicts are resolved at integration.
- Automatic selection requires effective Go (direct or inherited from an epic) as listed by `docket ready --go --json`, and an ID in `docket capacity --json` `next`, even when an answered question defines scope.
- `loop.md` stays the stage record.
- The coordinator, not this build, records the five dispatch decisions in `builds/dot-dev/loop.md`.

## Scope and boundaries
- Edit only `builds/dot-dev/blueprint-draft.yaml` in this worktree. Change only what the two corrections need, plus any line that contradicts them (for example the PR-combining sentence at line 132 must match "combine only when they cannot merge separately").
- Do not edit the skills repo, docket config, tickets other than claiming dot-dev, or anything live. No `task dot:symlink`, `install` or `sync`.
- Public repo: no user name, host name, mount path or key path in tracked files.
- Twelve sibling builds are running in other `dotfiles-*` worktrees (dot-6el.7 to .18, dot-xty, dot-9tp); none touches this file.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-dot-dev devserve up`; otherwise use the launch owner dotfiles-checklist. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/dot-dev/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Both rules corrected and no remaining sentence in the draft contradicts dispatch's Go queue or parallel rule (list each changed line in the report).
- The file still parses: `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" builds/dot-dev/blueprint-draft.yaml` exits 0.
- `task ci:run` passes; one conventional commit (`docs(blueprint): ... (dot-dev)`).

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
