---
id: dot-kqg
title: "Merge guard: read the owner's approval from docket's single approval record"
type: feature
status: closed
priority: 1
parent: null
blocked_by: []
related: ["dot-la3"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 87 (owner approved at head d786e14, merge 340c442) and activated by syncing the main checkout. Live guard refused a merge of a pull request with no record (approved false, reason closed -> 'No approval on record'); hook suite and task ci:run pass on a fresh checkout of master. Docket coordinator's comparison against the live paths exited 0: 12 record cases 0 mismatches, 137 command checks 0 discrepancies. Not yet exercised: a real allowed merge under the new record."
---

## Why
Owner decision in docket (docket-q-88a102cd1dc3aebb): every pull request approval becomes one dedicated record, written only by the docket window, and both merge guards judge by it. Today our guard reads the approval from docket question records and reads the pull request's head from GitHub itself (dot-la3). Docket's cutover build (docket-of9) makes one command the single source of truth. Requested by the docket coordinator; the contract is in docket's spec, docs/specs/pull-approval.md, section 'Contract for the guards' (currently in the local worktree docket-approvalcutover, read only).

## What to build
In agents/claude-hooks/merge-approval.py, replace the approval lookup (require_record, isolated for this in dot-la3) and the guard's own GitHub read:
- Run the installed docket pull show URL --json in the uniquely resolved configured checkout.
- The only allow is exit 0 with exactly one JSON object of exactly five keys: version 1, pull equal to the exact canonical URL, head of 40 lowercase hex equal to the single literal --match-head-commit on the command, approved true, reason owner_approved.
- Everything else refuses: approved false, nonzero exit, the old nested verdict shape, malformed or extra output, timeout, a failed command even with empty stderr. No fallback to questions, notices or older receipts.
- Watch-only repos stay refused. Only an immediate pinned merge; --auto stays refused.

## Acceptance
- [ ] The allow case and every refusal above are covered by hook tests with a fake docket; each refusal says what to do next
- [ ] No code path reads approval questions any more
- [ ] task ci:run passes; AGENTS.md describes the new source of truth
- [ ] Docket's extended verify-merge comparison shows zero mismatches after install (run by the docket coordinator)

## Ask first
Install order. Do not merge this until the docket coordinator says docket's side is installed: merging earlier refuses every merge, merging later than the new writer leaves a window where approvals are not seen. The docket coordinator pauses docket merges across the switch; its build report gives the safe order and rollback. Build it ready to merge, then hold.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: Install order proposed by the docket coordinator (2026-12-15, to be confirmed by docket's cutover build report): (1) docket-of9, dot-kqg and the skills guard switch are all built and held; (2) the owner approves all three while docket still writes question records; (3) docket merges and installs docket-of9: from then Approve writes only the new record; (4) dotfiles and skills merge their guard pull requests under the still-old guards using the step 2 approvals, heads unchanged; (5) docket's comparison shows zero mismatches and merges resume. Consequence here: once the owner has approved dot-kqg's pull request, push nothing more to its branch; a changed head after step 3 cannot be re-approved without rolling docket back. Publish dot-kqg only after dot-inp is merged or known not to conflict.
- 2026-12-14 user: Refined cutover order from docket (2026-12-15), replacing the earlier note: (1) all three pull requests built and held at final heads; (2) owner approves all three while everything is still old; (3) all three MERGE under the old guards before anything is installed or activated; (4) all merges pause in all three repos, docket is installed, then both guards are activated; (5) comparison run shows zero mismatches, merges resume. For dotfiles: merging on GitHub does not activate the guard; activation is syncing the main checkout (sync-main.py), because the hooks folder is a symlink into it. So after merging dot-kqg, do NOT sync the main checkout and merge nothing else until the docket coordinator says activate. Rollback: check the main checkout back out at the previous master commit.
