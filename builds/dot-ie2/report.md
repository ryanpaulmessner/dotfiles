# dot-ie2 report

Keep one coordinator per active repo and parallelize approved tickets as child builds. Two equally eligible coordinators in one checkout stop docket notices under PR #74, and separate spaces do not protect shared records during sync. If integration becomes a bottleneck, give a temporary lead build one approved ticket and keep publication with the repo coordinator.

Note: /home/rpmessner/dev/dotfiles-coordres/notes/2026-12-13-research-coordinator-per-initiative.md

Commit: 5cf3ed4f3a5e5b07ea57e75fa7a19939e9138b7a on docs/dot-ie2-coordinator-per-initiative.

## Draft docket question for dot-ie2

Title: Should an epic ever get its own coordinator inside a repo?

Ask: When two epics run in one repo, who should launch builds, handle questions and Go marks, and publish changes? Separate Herdr spaces can group the work, but docket currently selects one recipient per repo. New repo onboarding remains under dot-7zo.17.

Options:

1. Keep one coordinator per repo with ordinary parallel builds only.
2. Design independent epic coordinators, including epic routing, shared capacity reservations, and a single writer for repo records and sync.
3. Keep one coordinator per repo and allow a temporary lead build for a large epic. Give it an approved integration ticket, not dispatch or publication authority.

Recommendation: 3. It preserves a single owner for decisions and publication without changing docket or Herdr. Reconsider 2 if approved work repeatedly waits for coordinator attention while slots are free.

## Verification

`docket check`, `git diff --cached --check`, `task ci:run`, and both commit hooks passed. Only the note was committed. The pre-existing untracked `.pi/` was left untouched. No windows or terminals started.

Read-only checks confirmed separate build parents for docket, skills and form-engine, with docket also parenting dotfiles. The installed `docket coordinator --json` returned unknown command despite the merged source at 82e57b6. Routing is source-verified, not tested against the running window. The owner accepted sk-d3m launch defaults in sk-q-22acb866e8ad6ad0. No questions or marks changed.
