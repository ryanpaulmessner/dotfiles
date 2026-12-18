---
id: dot-77u
title: "Point chat questions to a listed project when the checkout isn't in Docket"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["dot-4dg"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in pull request 9 after the full local checks passed. Agents in projects Docket does not list are told to file questions in a listed checkout. Not tried in a live session."
---

## For you
Questions an agent asks you in chat always reach you as cards, even when the agent works in a project that Docket doesn't list.

## Why now
The Docket chat reported this on 2026-12-17. The Stop hook tells it to file a question with `docket question new`, but its checkout is not in the Docket config, so the card never appears in your window. It then either files an invisible card or ignores the hook. The code confirms it: recorded-asks.py checks `configured(root)` for the global coordinator only, and the reminder text is the same everywhere.

## Touches
`agents/claude-hooks/recorded-asks.py` and its tests, plus the Stop hook section of AGENTS.md. When an owner chat or repo coordinator ends on a question in a checkout that is not listed, the reminder says so and names a listed project's checkout to file it in. Decide which listed project to name when there are several, and what to say when none is listed. An open question cited from that other checkout must count as filed, because the hook looks up open questions only in the current checkout.

## Leaves alone
The wording and behaviour in listed checkouts, which roles are reminded, the once-per-turn limit and the Docket config itself.

## How to check
Hook tests, red first. In an unlisted checkout an owner chat gets the new reminder naming a listed checkout. In a listed checkout the reminder is unchanged. Filing in the named checkout, or citing its open question, ends the reminder. An unreadable config does not block the turn repeatedly. Run task ci:hooks and task ci:run.

## Risk or cost
Low. A card filed in another project can look out of place, so it should name the project it is about. Upstream also changed this hook (dot-4dg), so build after that merge.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
