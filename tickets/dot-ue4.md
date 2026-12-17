---
id: dot-ue4
title: "File guards: no agent can create or edit a pull request approval record"
type: feature
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 85 (owner approved at head 6e63e7b, dot-q-7b2f7ecc17f72d8a). Hook suite and task ci:run pass on a fresh checkout of master. The installed guard, given hook input only, refuses a redirect into a repo's approvals folder and a mkdir under the data-home approvals folder, and allows a read and an unrelated path. Replay of 1,165 past shell commands showed no verdict change. Not verified: live agent sessions, and the docket window publishing a receipt."
---

## Why
Owner decision in docket (docket-q-eb159f21be0f3571, accept): pull request approvals are moving to one dedicated record per repo, written only by the docket window. The folders that will hold those records must be protected so no agent can forge or alter an approval. Docket's cutover to the new records waits on this guard and the matching one in skills. Spec in the docket checkout: docs/specs/pull-approval.md. Requested by the docket coordinator.

## What to build
Protect two locations, recursively, against agent writes from both the Bash guard and the file-write guard (Edit, Write, NotebookEdit):
1. The docket/approvals folder inside Git's common directory, in every repo (shared by linked worktrees, never committed).
2. The docket/approvals folder under the XDG data home (default: .local/share under the home folder), used for watch-only repos.

## Acceptance
- [ ] A Bash command that writes, moves, copies, links or deletes anything under either location is refused, from a main checkout and from a linked worktree, including when the path is reached through the worktree's own Git folder
- [ ] Edit, Write and NotebookEdit to a path under either location are refused
- [ ] Reads are allowed; XDG_DATA_HOME set to another folder is honoured
- [ ] The refusal says approvals come only from the owner's Approve on docket's Pull requests screen
- [ ] Hook tests cover both locations and both guards; task ci:run passes; AGENTS.md says the folders are protected

## Notes
The merge guard's reading of approvals moves to these records in a later docket slice; this ticket is only the write protection.
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: Spec location (from the docket coordinator, 2026-12-15): on docket's GitHub main, not yet in its main checkout. Read it with: git -C ~/dev/utils/docket show origin/main:docs/specs/pull-approval.md (after a fetch there).
