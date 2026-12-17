# dot-v1l round 2

Fetched and branched `docs/dot-v1l-merge-rule-wording` from `origin/master` at `444fe27e0bd27b3b9508f06af5e2018ac2ccd514`. Commit `ffc7c17` applies exactly the two replacements accepted in `dot-q-b655bfdfc536d16e`: `agents/dev-root/AGENTS.md:32` (merge sentence only) and `docs/specs/herdr-workspace.md:101–102`. Reviewed the diff: two files, three lines replaced, no other edits. No push.

Tracked-file searches in both directions for PR/merge and approval/question/chat/confirm terms found no other non-record instruction to approve PRs through questions or chat. Two distinctions: `agents/README.md:22–24` describes the hook's underlying confirm record, not how to request approval. `docs/specs/herdr-workspace.md:25` still says “Questions and approvals happen in chat” in the general foreman non-goals section, not specifically about PRs. Left both unchanged as directed.

`git diff --check` passed. `task ci:run` and commit-msg CI both ended `✅ All CI checks passed`. Pre-commit checks passed; docket reported existing stale go and idle claim warnings. Ready for coordinator publication.