---
id: dot-19j
title: "Check author and committer addresses on work commits"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: dot-ebo
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in pull request 7 with all 11 checks passing. Agent commits in work repositories are refused when the author or committer address is wrong, empty or unverifiable. Commits made by cherry-pick or rebase are not covered."
---

## For you
A work commit cannot carry your personal address through Git's author or committer settings, even when the main email setting is right.

## Why now
The work email check (dot-ebo) compares user.email only. While reviewing it on 2026-12-17 the coordinator replayed inert commands through the built hook and these were allowed with a personal address: GIT_AUTHOR_EMAIL, GIT_COMMITTER_EMAIL, --author, an author.email setting and an inline HOME pointing to another Git config.

## Touches
agents/claude-hooks/lint-approval.py and test_lint_approval.py. Check the effective author and committer addresses in work repositories, with the same refusal message.

## Leaves alone
Personal repositories, existing commits, the configured identities and the other commit checks. Decide whether --author for a colleague's work should stay allowed.

## How to check
Red tests first for each input above, using disposable repositories and synthetic addresses. Matching addresses and personal repositories still pass. No refusal prints an address. Run task ci:hooks and task ci:run.

## Risk or cost
Too strict a check could block legitimate commits made on a colleague's behalf.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
