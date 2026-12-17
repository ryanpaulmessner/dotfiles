---
id: dot-36z
title: "Stop refusing ticket text with backticks when the command has a cd or a pipe"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-rv6"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "Merged as pull request 99 at the owner-approved head; base had not moved since the publish gate (181 guard tests, task ci:run). Installed guard: the skills coordinator verbatim command passes with cd, with a pipe and with both. Not verified: macOS."
---

## For you
Agents can file or update a ticket whose text contains backticks and angle brackets (for example `ticket=<id>`) in the usual way, with a `cd` in front or a pipe behind, without the guard refusing it as an owner action.

## Why now
The skills coordinator hit this on 2026-12-16, one day after dot-rv6 was meant to stop this kind of refusal. I reproduced it through the installed guard: the same `docket new ... --body '...'` passes when it is the whole command and is refused ("Owner action or unclear target") as soon as it follows `cd <checkout> &&` or is piped into a script. Removing the backticks or the `>` from the body makes it pass. Cause, from reading the code: the rule that treats message text as data only looks at simple top-level commands, so a command joined with `&&`, `;` or `|` never gets its message text set aside.

## Touches
`agents/claude-hooks/docket-owner.py` (`message_data`: find docket invocations inside `&&`, `||`, `;` and pipe chains, not only top-level simple commands) and `test_docket_owner.py`. No other guard.

## Leaves alone
Which values count as message text (single-quoted body, reason, ask, title, note text, owner-request quote). Everything a message value is not: redirects, substitutions and later commands in the same line are still checked. Double-quoted bodies keep today's stricter handling.

## How to check
Hook tests, red first, using the skills coordinator's command verbatim: refused today with `cd ... &&` in front, with a pipe behind, and with both; all three pass after. Twins that must stay refused: the same line followed by `&& docket go x --owner`, the same body followed by a real redirect into a record folder, and an owner flag as a real argument after the body. Then replay the saved command through the live guard after merge.

## Risk or cost
Low. It widens where message text is recognised, not what counts as message text; the twins guard against a real command hiding behind a message.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Deferred by request
