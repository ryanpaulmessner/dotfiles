# Review of dot-ebo at 87c715b against e5ad71f

## Standards

No findings. The change stays in the commit hook, its helper and tests.

## Spec

No open findings. The Important finding from the first review is fixed. The coordinator replayed 16 inert payloads
through the built hook in a disposable home with synthetic addresses. `--config-env`, numbered Git settings and
`-c include.path` with a wrong address are refused. Matching work commits and personal repositories pass.
No refusal printed an address.

## Risk

**Minor**, excluded by the round 2 brief: a commit can still carry a personal address when `user.email` is correct.
The hook allowed `GIT_AUTHOR_EMAIL` and `GIT_COMMITTER_EMAIL` (inline), an inherited `GIT_AUTHOR_EMAIL`, `--author`,
an `author.email` setting and an inline `HOME` pointing to another Git config. These need a follow-up ticket.

No existing work checkout would be newly refused. The effective address matched the expected one in every work
checkout found up to two folders deep.

## Verification

The coordinator reran the gates at 87c715b. `task ci:hooks` passed 193 tests. `task -C 4 ci:run` and
`git diff --check e5ad71f...HEAD` exited 0. The worktree was clean.

## Verdict

Ready to publish after dot-vtb, whose commit e5ad71f is the base of this branch.
