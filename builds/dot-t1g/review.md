# Review: dot-t1g (round 1)

Head 69599f491ab777d30d0ae7bd23fcd036a94c6998 against base 7d3c177b231a74d607c73623246663413f0db64f. Reviewer: coordinator t5cb. `python3 -m unittest test_roles`: 26 tests OK.

## Standards
Pass. The kill check reuses `target()`, `probe()` and the shell walk. No new registered script. Moving the owner-chat branch keeps its old allow and refuse outcomes: an unlabelled target is allowed, and a labelled or unreadable target is refused.

## Spec
Pass for the four requested cases and for the issue-chat exclusion.

## Risk

### Important: scratch terminals are treated as builds
Dispatch labels gate and scratch terminals `scratch=1` plus `ticket=<id>`. This build's own gate terminal, t6d2, carries `{"scratch":"1","ticket":"dot-t1g"}`. The check skips only `role=issue-chat`, so `hc kill` on a hung gate terminal is refused until the build reports. That breaks the documented `gate_stalled` procedure: go-queue.md tells the coordinator to stop a hung gate that belongs to its own build. It also blocks a build from stopping its own gate or scratch session mid-round. Scratch terminals are not builds; orient and retire already treat `scratch=1` separately. Fix: leave `scratch=1` terminals to the existing policy, as with issue chat, and add a test.

### Minor (not blocking)
- A machine-qualified address (`machine/t5`) always refuses with "could not resolve", and the recovery-event escape can't help because the refusal comes before it. Builds on other machines are rare; fail-closed is acceptable. Say so in the report.
- Expect a conflict with dot-apt (PR open) in the same refusal block of `role_commands.py`: it adds an `unknown`-identity message there. Publish merges the base, and the coordinator resolves small conflicts.

## Verdict
Send back for the scratch exclusion.
