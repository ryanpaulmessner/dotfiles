# dot-wpb — role checks

Branch `feat/dot-wpb-role-turn-end-checks`, base `d898e2f52ceab562ed5d64cbea243fceb7fe40af`:

- `45f15fe7b8b05104a2f17bdf10f8516e3fbd026c` — split Stop and shell checks by live role, tests and AGENTS.md.
- `f4c347b329a72ca286b660121c521e2d69153e9a` — avoid writing bytecode when CI imports the new Stop fixture.

## Behaviour changes

- `coordinator.py` checks the caller's live address, labels, resolved launch cwd against the hook's main checkout, and unique local holder from the role-filtered list. No terminal-name inference. Ticket/scratch/build takes precedence. An unlabelled live session now gets **no repo Stop reminders even in a configured checkout**. Only an unset `HC_TERMINAL_ID` retains the checkout-only fallback. Global routing and notices remain separate.
- Both chat and coordinator get the ask reminder. Chat skips stalled Go. Conflict and unknown report the gap and allow Stop. Duplicate checks run on relevant Stops and listed commands only.
- The shared shell walk calls `role_commands.py` on executable words. Chat, conflict and unknown cannot run the 23 listed operations. `hc send/keys/kill/rm` are restricted only for ticket-labelled or unreadable targets. `closeout.py approved` and `regate` aren't on the list. Existing guard refusals still apply and can take precedence, e.g. an invalid push refspec. No registration changes. Pi gets the pre-command check through the shared script (`pi/house-guard/index.ts:10–17` in skills); this was inspected, not run.
- Confirmed with t16s: a timed-out `hc get` cannot prove build exemption; the unknown rule wins. Normal build work is off-list. The practical exception is `hc send` for questions/reports: readable ticket callers skip target lookup; even an unknown caller can send if the target is readable and has no ticket. A full Herdr outage can prevent that send. Each lookup has a 2 s timeout. The filtered list must include the caller; a missing caller is unknown. No other policy decisions needed.

## Hook evidence

Real CLI hooks, temporary Git main checkout, recording stand-in `hc`, stalled `demo-1`. Commands were inert hook input, not executed.

```text
stalled-go.py, owner-chat: exit 0, stdout='', stderr=''
stalled-go.py, coordinator: exit 0, stderr=''
{"decision": "block", "reason": "Stalled Go tickets:\ndemo-1: Task 1\nFor each ticket: launch a build, record a hold with a reason, or file the question or owner step it awaits."}
stalled-go.py, failed hc get: exit 0, stdout='', stderr:
Herdr identity unknown; skipping Stop check.

block-dangerous-shell.sh, owner-chat: exit 2, stderr:
BLOCKED: coordinator-only: write an instruction note on the ticket instead
Command: docket close demo-1
block-dangerous-shell.sh, failed hc get: exit 2, stderr:
BLOCKED: coordinator-only: write an instruction note on the ticket instead
Command: docket close demo-1
```

## Added wall time per command (ms)

Median new minus median base, 12 alternating pairs per cell, complete shell hook vs `git archive` of base, same fixtures and shfmt. Parentheses give hc calls per command. The stand-in measures subprocess overhead, not live server latency. Baseline medians 41.9–42.6 ms.

| Caller | `git status` | `hc send loop hello` | `hc run true` |
| --- | ---: | ---: | ---: |
| Ticket build, no role | 0.0 (0) | 12.1 (1) | 12.7 (1) |
| Unlabelled | 0.0 (0) | 13.1 (1) | 12.2 (1) |
| Coordinator | 0.3 (0) | 13.2 (2) | 14.0 (2) |
| Chat | 0.0 (0) | 14.1 (3) | 13.2 (2, refused) |

## Standards

Reviewed the diff from the pinned base in this session. Boundary discipline: validate Herdr responses centrally, classify shell arguments separately from probes. Found new bytecode from the CI script's fixture import, fixed in `f4c347b`. Direct `python3 agents/claude-hooks/test_recorded_asks.py`: 7 passed, no new bytecode. No open standards findings.

## Spec

Initial identity tests errored on missing identity; Stop tests exposed the old checkout fallback and missing diagnostic. Shell tests before implementation: 78 failures and one missing-call-log error. Additional red cases for uv script execution and malformed roles were fixed. Existing allow cases are regression controls, not claimed to have failed before. Tests cover every listed action across chat, conflict, unknown, coordinator and unlabelled. No open spec findings in the stand-in tests. Live pair trial deferred as required.

## Risk

Safety fact (level 4): ordinary commands don't depend on Herdr and a readable ticket caller can report without inspecting the recipient. `test_reads_and_data_need_no_herdr` and `test_fast_paths` check the call log; see timings above. Owner, removal, push and merge refusals were exercised across roles. No changes to commit hooks, registration, services or persistent data. As with the existing walk, this is a literal-command guard, not a sandbox for arbitrary computed shell code. Herdr can change between the snapshot and execution. No open Critical/Important review findings. Declined live testing of pi and the trial pair per brief.

## Final gates and handoff

```text
nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks
Ran 153 tests in 65.264s
OK
GOMAXPROCS=4 RAYON_NUM_THREADS=4 TASK_CONCURRENCY=4 nice -n 19 task ci:run
✅ All CI checks passed
git diff --check d898e2f...HEAD: exit 0
git diff --exit-code HEAD: exit 0
```

`docket check` in main returned valid, no errors; unrelated warnings for dot-7zo, dot-7zo.17, dot-aut and dot-frv. Removed generated test bytecode. No tracked changes or new untracked files remain. `git status --short -uall` still shows only `?? .pi/jev-lens.log`, the active harness log already present at start; left intact. No test terminals started or stopped. No push, install, ticket changes or live trial. Coordinator owns publication and the live pair check.
