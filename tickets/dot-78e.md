---
id: dot-78e
title: "Ask for lint approval only for the gate script, the lint floor and guard"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "Merged as pull request 95 (83466e0) at the owner-approved head. Live commit guard on a scratch clone of docket: a new file under scripts/mac passes, a change to scripts/gate.sh is refused pending approval. Publish gate ran 171 hook tests and task ci:run on the merged tree; base did not move, so no repeat suite."
---

## For you
In the docket repo, agents are no longer stopped to ask your approval for adding or changing ordinary scripts. Your approval is still required for the three things that set the quality bar: the gate script, the lint floor, and everything under `guard/`.

## Why now
You chose "Mechanical fixes" in docket question docket-q-b7a29bbe65677737 on 2026-12-16. The commit guard asked for your approval to add new files under `scripts/mac/`, which cost one question and a stalled commit for files that are not lint configuration.

## Touches
`agents/claude-hooks/lint-approval.py` and its tests. Today it protects four whole trees (`.cargo/`, `guard/`, `scripts/`, `.github/workflows/`) plus the lint tables in every `Cargo.toml`. Narrow the `scripts/` tree to the gate script only. Keep the lint tables and profile checks, and `guard/`. The build confirms the exact gate script path and what in `.cargo/` and the workflows counts as the lint floor with the docket coordinator before changing them, and asks if unsure. The commit hook section of `AGENTS.md`.

## Leaves alone
How approval is recorded and checked (the fingerprint question). The shell, merge and file-write guards. Any repo other than docket.

## How to check
Hook tests, red first: a commit adding a file under `scripts/mac/` passes without a question; a commit changing the gate script, a lint table, or a file under `guard/` is still refused until the fingerprint is accepted. Then one real commit of each kind in a scratch clone of docket.

## Risk or cost
Low to medium. Narrowing too far would let an agent weaken the gate without you seeing it, so the still-protected list is agreed with the docket coordinator and written into the tests.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
- 2026-12-16 user: Protected list from the docket coordinator (t1fx) on 2026-12-16, docket tip c97e4ad. Protect: scripts/gate.sh, scripts/lint_floor.py, scripts/guard-text.sh, scripts/guard_text.py, everything under guard/, deny.toml, clippy.toml, rustfmt.toml, the [lints] tables in Cargo.toml files (and profile checks as today), everything under .github/workflows/. Keep .cargo/ protected although the folder does not exist today. Not protected: other files under scripts/ (the false hit was scripts/mac/*).
- 2026-12-16 user: Coordinator correction to the build, 2026-12-16: the only narrowing is the scripts/ tree to the four named scripts. Protections that already exist (TOML configs at any depth, rust-toolchain and mise files, guard/, .cargo/, workflows, Cargo.toml lint tables) stay exactly as they are; they are not additions and are not reduced to root-only.
