# Review: dot-6ug at 53b5c2f

Self build by the coordinator; reviewed against the ticket and AGENTS.md.

## Standards

- Lookups strip inherited `GIT_*` variables, as `coordinator.probe` does and AGENTS.md requires.
- Every started lookup is killed and reaped in `finally`, including on an early return.
- No findings.

## Spec

- The ticket offered a 1 second limit per lookup. That alone would break dot-77u's
  `test_slow_checkouts_do_not_hide_a_later_open_question`, since three slow checkouts would use 3 s of a 2 s total.
  The change instead starts all lookups at once and gives each the whole 2 s total. That matches the ticket's two
  checks: a busy lookup still counts, and a slow checkout cannot hold the hook past its total.
- New test `test_busy_checkout_still_counts`: a 0.6 s lookup behind a 6 s one. It failed on master (1.2 s run,
  reminder given) and passes now.
- `test_recorded_asks` passed 3 of 3 at low load, and 10 of 10 under 36 CPU hogs (load average 85). Master also
  passed 10 of 10 under that CPU load, so CPU load alone does not reproduce yesterday's failures. The 0.6 s stub is
  the deterministic reproduction.
- Commit check `task ci:run` passed at commit.

## Risk

- Processes started per Stop: cited questions times listed checkouts, normally one to a few.
- Output is read after exit. An answer over the pipe buffer (about 64 KB) would block until the deadline and count
  as not open, which gives a reminder. A question record is far smaller.

Findings: Standards 0, Spec 0, Risk 0 blocking.
