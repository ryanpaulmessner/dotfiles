---
id: dot-la3
title: "Merge guard: an approval counts only for the commit the owner approved"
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
close_reason: "Merged in pull request 81 (owner approved at head 2bc36eb, dot-q-cde670fd4f45efd8) after docket-fq7 was installed. Hook suite and task ci:run pass on a fresh checkout of master. Live proof: the installed guard refused an unpinned merge of pull request 83 and allowed the same merge pinned to its approved head. Not verified: a moved head on a real pull request, and docket's verify-merge comparison (the docket coordinator reruns it)."
---

## Why
Today an Approve on docket's Pull requests screen is recorded against the pull request's URL only. If more commits are pushed after the owner approves, the merge guard still allows the merge, so the owner can end up merging changes he never saw. Docket's side (docket-fq7, owner's rule: any change asks again) now records the head commit shown at approval and treats the approval as valid only while the pull request's head is that commit. The guard here does not know that yet.

## What to build
In agents/claude-hooks/merge-approval.py:
- Read the pull request's current head and state (gh pr view with headRefOid and state; any failure refuses).
- Require state OPEN.
- Require the last history entry of the answered confirm question to be an accept whose head equals that commit. Approvals recorded without a head never authorise a merge.
- Require a literal --match-head-commit equal to that commit on the merge command, so GitHub refuses a racing push.
The docket coordinator's proposed patch text is in the docket checkout: builds/docket-fq7/report.md, section 'Proposed dotfiles patch'.

## Acceptance
- [ ] A merge is allowed only when the approval's recorded head equals the pull request's current head and the command carries the matching --match-head-commit
- [ ] Moved head, missing head, closed pull request and a failed gh read are each refused with a message that says what to do
- [ ] Hook tests cover each case; task ci:run passes
- [ ] AGENTS.md and agents/dev-root/AGENTS.md give the new merge command form
- [ ] Docket's verify-merge comparison shows no discrepancies after the change (ask the docket coordinator to rerun it)

## Ask first
Order matters: docket-fq7 must be merged and installed on this machine before this change merges, or every merge is refused. Do not launch until the docket coordinator confirms it is installed.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: 2026-12-15 coordinator: building now against the record shape in docket-fq7's report so the change is ready; it will not be published or merged until the docket coordinator confirms docket-fq7 is installed on this machine.
