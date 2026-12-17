---
id: dot-dev
title: "Write the house workflow as an Open Factory Spec blueprint and decide what reads it"
type: decision
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-14
close_reason: "Owner picked close (dot-q-d5e9c9a3cfb5a5af): the workflow blueprint stays a checklist the coordinator follows by hand and no runner is built. Blueprint merged in pull request 48; the five-decision trial is recorded in builds/dot-dev/loop.md with no mistake recurring."
---

## Question

Nothing reads Open Factory Spec files or queues work for Herdr from them today: the coordinator session follows the `dispatch` skill by hand. What is the factory definition for the house workflow (spec, tickets, build, review, try-it, publish), and what reads it?

## Direction from Ryan (2026-12-12)

Probably end at a docket runner: a command that reads the blueprint, watches for ready tickets and launches Herdr builds stage by stage, writing each ticket's `stage`. Start smaller: the coordinator (the `dispatch` skill) or some scripts read the blueprint first; formalize into the docket runner after it has been used for a while.

## To settle

- The blueprint itself: stages, the worker and model per stage, where the human gates are. Research: builds/dot-vi4.4/report.md (what the spec requires; Warp's examples are not OFS 0.1).
- Step one: what the skill or scripts read from the blueprint, and what stays prose.
- What would trigger moving to a docket runner, and what that does to docket's 'no service' rule (docs/specs/docket.md in the docket repo lists a factory runtime as a non-goal, so it needs a spec change).
- How this relates to one coordinator per initiative (dot-ie2).

Not before the docket window exists.

## Notes
- 2026-12-13 user: 2026-12-13: Ryan accepted question dot-q-dcbcbf6b1353a99b: start with the coordinator reading the blueprint as a checklist on one ticket, no new tooling, and report where blueprint and real flow disagree.
- 2026-12-13 user: 2026-12-13: Ryan chose (question dot-q-b6e3ab664ee7ea12) to fix the six pilot disagreements, keep the blueprint a description the coordinator follows by hand, and revisit a runner after docket's wake-ups and build limit exist (docket-dnc.30.3, .30.4). Draft updated for all six.
- 2026-12-13 user: 2026-12-13: owner chose A (question dot-q-6ce5f156a051ac2f): keep the blueprint as a checklist, correct its Go and overlap rules, record five dispatch decisions after skills sk-d3m lands. Research merged in pull request 37. Remaining work waits on sk-d3m.
