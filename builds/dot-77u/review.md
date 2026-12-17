# Review of dot-77u at f3f0b6b

Accepted. No blocking findings.

## Standards

Scope holds: the Stop hook, one helper in `coordinator.py`, tests, its AGENTS.md paragraph and the agreed ignore lines.
`docket_config` and `configured` keep their behavior for the other hooks.

## Spec

Read the full hook change and replayed 16 Stop events of my own with stub `hc` and `docket`. All matched:

- An unlisted checkout names the first usable listed one, skips a missing path and quotes a path with a space.
- Filing in any listed checkout, or citing an open question there, ends the reminder. Filing locally, filing elsewhere
  or citing an answered question does not.
- No usable listed checkout stays quiet. A broken config keeps the old reminder.
- Listed checkouts keep the old text. Builds, second stops and turns without a question stay quiet.

## Risk

Minor, accepted:

- The limit for looking up a cited question is now 350 ms, also in listed checkouts. It was 1 second for the listing.
  Lookups took a median of 44 ms and at most 51 ms here at load 17. A miss costs one extra reminder.
- Only a `cd` directly before the filing is recognized. Commands in between cost one extra reminder.

Builder's gates: 16 focused tests, 214 guard tests and `ci:run` passed. The publish gates rerun them on merged master.
