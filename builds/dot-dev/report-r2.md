# dot-dev round 2

Keep the blueprint manual and finish coordinator startup before building a runner. The six stranded Go marks trace to one dead address and one stale claim, and `capacity.next` already lists what fits without reserving a slot. Record five dispatch decisions in dotfiles, then try a read-only skills helper only if the same comparison mistake recurs twice.

Note: `/home/rpmessner/dev/dotfiles-runner/notes/2026-12-13-research-runner-revisit.md`

## Draft docket question for dot-dev, choice

**Should a runner read the factory blueprint now?**

Wake-ups and build limits exist. Dispatch already checks Go and capacity. Docket fixed the two observed Go delivery gaps, but two launchers can still see the same last slot. Which step should we take next?

- A. Keep the checklist, correct its Go and overlap rules, and record five dispatch decisions in dotfiles after `sk-d3m` lands. Recommended.
- B. Build a read-only skills command now to explain candidates and holds. Leave launching to dispatch.
- C. Spec a skills-side launch loop now, including shared slot reservations and crash recovery. No publication or merge authority.

Evidence: `notes/2026-12-13-research-runner-revisit.md`, `builds/dot-dev/blueprint-draft.yaml`, `builds/dot-dev/report.md`.

Commit: `bc854883922b09ccd983e3c2648ca1c4e19be1c8` on `docs/dot-dev-runner-revisit`.

Verified: `docket check` valid, `task ci:run` passed, staged diff check and both commit hooks passed. Only the note changed. No live trial, owner actions, or scratch windows. The state-machine-skeleton principle led to a decision table over fresh reads rather than a second persistent workflow. The note path uses the worktree equivalent of the main checkout path returned by docket.
