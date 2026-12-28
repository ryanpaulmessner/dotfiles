---
id: dot-ron
title: "Hook tests pass on a busy machine"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-24
closed: 2026-12-24
close_reason: "Hook tests share one stand-in script that macOS has already checked, instead of writing a new executable for each case. Three full runs at once passed while the load rose from 18 to 31. Merged in PR 22."
---

## For you

Publishing stops failing just because the Mac is busy. A real failure still stops it.

## Why now

Four publish attempts on 2026-12-23 and 2026-12-24 (two for dot-5rb, two for dot-fdn) stopped on hook tests that then passed several times alone. Each attempt costs more than 10 minutes, and a different test fails each time.

## Touches

- The hook tests in `agents/claude-hooks`: find why a stand-in program that only prints text can miss a 1 to 2 second limit, and remove that cause.
- `task ci:hooks`, if the fix belongs in how the tests are run.

## Leaves alone

- The time limits the live guards use, and what they refuse when a lookup fails.
- The number of tests, and what each one checks.

## How to check

- `task ci:hooks` passes three times in a row while other heavy work keeps the load above the number of cores.
- A test that is broken on purpose still fails the run.

## Risk or cost

A careless fix, such as retrying every failed test, could hide a real failure. Any retry must be limited to a lookup that timed out, and must be printed.

## Visual change

No

## Details

Failures seen: `recorded-asks` and `stalled-go` timing tests, four `test_merge_approval` tests (a Docket lookup), and one `test_roles` test (a Herdr lookup). The lookups are shell stand-ins, so the delay is in starting processes. The full run takes about 11 minutes for 374 tests.

## Notes
- 2026-12-24 docket: Backlog: Created without an approved epic
- 2026-12-24 user: Cause found: every test wrote new stand-in programs, and macOS security-checks a new executable on its first run. Measured with 60 runs of each: 180 ms median for a new file, 8 ms for one that has run before. The tests now link to one shared script instead. All hook tests passed once with the change, starting at load 28. Three full runs and the commit follow once dot-fdn has published.
- 2026-12-24 user: Also fixes test_installed_go_state: the installed go-state.py now calls docket instruction list, which the stand-in docket in that test refused. The live hook was not affected. This ticket now publishes before dot-fdn and dot-dlr, because every gate here fails without that fix.
