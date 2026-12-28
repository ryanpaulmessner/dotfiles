---
id: dot-fdn
title: "Take upstream guard and Docket install updates from 22 December"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-24
closed: 2026-12-24
close_reason: "Merged upstream through e363a1cf in PR 23. The guard now needs a recorded reason to stop an unreported build and refuses instruction notes from builds. The guard is declared to Docket and task doctor passes. Docket own installer was not run."
---

## For you

This fork catches up with the 23 commits added upstream since 22 December. Agents can no longer stop a build before it has reported unless they record a reason. Only the owner chat and the repo coordinator can write owner instruction notes.

## Why now

The owner asked for the latest upstream changes. Both sides added the same Docket version declaration in different places, so waiting makes the merge harder.

## Touches

- Shell guard: refuse `hc kill` on a build that has not reported, unless a stop reason is recorded. Scratch terminals are exempt.
- Shell guard: refuse instruction notes from builds and other sessions.
- Docket version declaration: keep one of the two versions, with one check in `task doctor`. Install and sync run it on both platforms.
- `task docket:install`: use Docket's own checked installer, which has a macOS script.
- Commit checks: also check that the Taskfile loads and the installer scripts parse.
- `AGENTS.md`: merge both sides. Correct one sentence from dot-5rb: when `shfmt` fails, the commit check refuses the command.
- Upstream's ticket and build records.

## Leaves alone

- The owner's approval of the exact version for every merge.
- macOS guard fixes, linked-repo rules, commit checks and local work policies.
- The fork's GitHub workflow, which runs only by hand. Upstream deleted its copy.
- Live Codex and Pi settings. Docket itself is not installed or upgraded.

## How to check

- `task ci:push` and `task ci:run` pass.
- Tests cover stopping a reported build, an unreported build and a scratch terminal, and instruction notes from each role.
- After merge, `task doctor` passes and shows one Docket declaration check. The declaration file still says version 1.

## Risk or cost

A wrong refusal could stop a coordinator from ending a stuck build. The recorded reason is the way through, so it must be tested on macOS. Reverting the merge undoes everything.

## Visual change

No

## Details

- Upstream master at e363a1cf. Trial merge conflicts: `.github/workflows/ci.yml`, `AGENTS.md`, `taskfiles/ci.yml`, `tickets/dot-apt.md`.
- Upstream tickets: dot-t1g (build stops), dot-r2r (instruction notes), dot-1d0 (Docket declaration), dot-5ff (local checks).
- The fork's own declaration came from dot-4jl and lives in `scripts/claude-hooks.py`. Upstream's lives in `docket-owner.py`. Git merges both without a conflict, so this needs a manual choice.

## Notes
- 2026-12-24 docket: Backlog: Created without an approved epic
- 2026-12-24 user: Build in Claude Code by the coordinator, not as a Pi build (owner direction, relayed by the owner chat). Still needs Go.
- 2026-12-24 user: First publish stopped at the gate: 4 of 374 tests failed because a Docket lookup timed out while the Mac was busy. This change does not touch that check. The same tests then passed three times alone. Publishing again unchanged.
- 2026-12-24 user: Second publish stopped at the gate: 1 of 374 tests failed because a test lookup passed its 2 second limit while the Mac was busy. It then passed 6 times alone. The next attempt waits for a sustained quiet period.
- 2026-12-24 user: Third publish stopped at the gate for a real reason: a test stand-in did not know a command that the updated dispatch skill now uses. The fix is in dot-ron, so dot-fdn publishes again after dot-ron is merged.
- 2026-12-24 user: The full hook run found one test helper that edited its stand-in in place, which the dot-ron change now blocks. Fixed before publishing.
