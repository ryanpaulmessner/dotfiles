---
id: dot-ebo
title: "Git author email check on work commits"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-11-16
closed: 2026-12-17
close_reason: "Merged in pull request 4 with all 11 checks passing. Agent commits in work repositories are refused when the effective user.email is wrong, missing or unverifiable. Author and committer overrides are tracked in dot-19j."
---

## For you
Catch a work commit that would use your personal Git email before the agent creates it.
## Why now
The shared Git config sets a default address, but an individual checkout can override it. The sensitive commit hook checks staged content without checking the target repository’s email.
## Touches
Add a work-only email check to agents/claude-hooks/block-sensitive-commit.sh and its tests. Use the target checkout, including git -C and linked worktrees. Read the expected work address from the existing dotfiles Git configuration. Tell the agent where to correct a missing or mismatched address without printing either address.
## Leaves alone
Personal repositories, Git history, the configured identities, commit signing and the existing secret and lint checks. Keep machine-specific paths and private addresses out of fixtures.
## How to check
Use disposable work and personal repositories with synthetic addresses. Verify refusal for a personal or missing work email and success for the expected email. Repeat with git -C and a linked worktree. The same personal address must pass outside work. Run task ci:hooks and task ci:run.
## Risk or cost
Incorrect work-repository detection could block personal commits or miss worktrees stored elsewhere. Cover both cases with tests before enabling the check.
## Visual change
No

## Details
Harness audit (~/dev/work/notes/doc-cleanup-2026-11-16/done-E.md (Handoffs) and skills.md, handoff 4). In block-sensitive-commit.sh: refuse git commit in a work repo when user.email is not the work email; message says to fix it in the dotfiles gitconfig.

- [ ] Planted: commit in a work temp repo with the personal email is refused
- [ ] A commit with the work email passes
- [ ] Non-work repos unaffected

## Notes
- 2026-12-17 docket: Backlog: No Go mark or approved epic after editing dot-ebo
