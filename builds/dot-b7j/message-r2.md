# dot-b7j fix round: fall back when docket cannot answer

Owner decision (question dot-q-dc299288709bc930): when `docket guard paths --json` cannot be read (missing, nonzero,
slow, malformed, unknown or missing keys, values failing validation, root mismatch), the guards protect exactly
what was protected before this change and let other writes through. Docket commands and merges still refuse.

## Wanted

- On query failure, file-tool writes and non-docket shell commands are judged against the built-in minimum list
  (today's `MINIMUM`, which must equal the pre-change protections: check it against the baseline commit and say so).
  A write to an ordinary file is allowed; a write to a built-in record location is refused exactly as on master.
- On query failure, a shell command that invokes docket (any of the invocation forms the guard recognises) is still
  refused with the existing query-failure line, and so is a merge (`pull checkout` and `pull show` are unchanged).
- A valid answer behaves exactly as round 1.
- Print one line on stderr when falling back (it is not shown to anyone today; it is for debugging), without
  changing the exit status.
- Do not cache the failure across processes. Keep one query attempt per process.

## Tests (through the wrappers, failing docket stand-in)

- Write tool to an ordinary file: allowed. Write tool to a question record in a configured checkout, to the docket
  config file, and under the Git common directory's hold folder: refused as on master. Approvals paths: refused as
  on master.
- Shell `mkdir` in a scratch directory: allowed. A `touch` inside the Git common directory's hold folder of a
  configured checkout: refused.
- `docket ready`: refused with the query-failure line. A merge command: refused.
- Replay again: baseline versus final with a FAILING docket must show zero differences for non-docket commands;
  report the counts, and list any difference.
- With a failing docket, a path only the newer inventory knows (for example the data folder's `pulls`) is allowed:
  assert it, so the trade-off is visible in the tests.

Update the AGENTS.md paragraph to state the fallback in one or two sentences. Same gates and report rules as the
brief. Append a "Round 2" section to the report and send the report path again.
