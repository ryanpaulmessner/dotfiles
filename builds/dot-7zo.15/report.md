# dot-7zo.15 — ready for coordinator

Commit `0d38896b454dc78cf16733e09724a11ecbecfa2d` on `test/dot-7zo.15-branch-ticket-tests`, reviewed against `a2b2fe65af0d4ff65c44d3083fd0247e5187fe42`. Includes the owner's go mark. Only the pre-existing untracked `.pi/` remains. No push or install.

## Standards

Ready. `agents/claude-hooks/test_branch_ticket.py` follows the merge suite's unittest and wrapper pattern. Both subprocesses receive only HOME and PATH. All seven tests passed even with GIT_DIR and GIT_WORK_TREE set to /dev/null. Commands under test are inert JSON. `taskfiles/ci.yml` runs `ci:branch-ticket:test` beside the merge suite.

## Spec

Ready. A scratch repo with prefix demo allows a matching sub-ticket and refuses a missing or foreign ID with `docs/demo-abc-short-name` in stderr. Plain, -u and --set-upstream forms covered. pr-assets, no docket.toml and an unresolved -C path pass. The wrapper rejects multiple refspecs even when both are valid; chained pushes pass only when both are valid (bad first and bad last tested). No rule defect found.

Pi: Node 26.13.1, HOUSE_GUARD_HOOKS_DIR=$PWD/agents/claude-hooks, `node ~/dev/utils/skills/pi/house-guard/test.ts`: 91 ok, all ok. The suite has no docket push fixture. Separately invoked the actual index.ts registered tool_call handler with a scratch cwd distinct from process.cwd(), prefix probe. It blocked docs/guide and docs/other-123 with `docs/probe-abc-short-name`, allowed docs/probe-123 and pr-assets. Recommend adding these four cases before Pi's PATH isolation, with GIT_* stripped from fixture and guard subprocesses. No skills edits.

## Gate

`docket check`: valid, no errors. `task ci:run` passed directly and via commit-msg. Gitleaks, formatting and conventional commit checks passed.

    Ran 7 tests in 0.317s
    OK
    Ran 8 tests in 0.565s
    OK
    ✅ All CI checks passed

Review: Standards 0 findings; Spec 0 findings. Nothing declined.
