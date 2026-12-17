---
id: dot-7zo.10
title: "Does pi report status to hc, and can one launch be both a child and a visible space?"
type: decision
status: closed
priority: 2
parent: dot-7zo
blocked_by: []
related: ["dot-7zo.2"]
supersedes: []
discovered_from: dot-7zo.2
labels: ["wayfinder:task"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "pi reports status natively and a child can be its own visible space; trust-prompt behaviour not reproduced; pi currently fails to start with extensions"
---

## Question

Three probes in a scratch terminal, with the user's go-ahead since they launch an agent: (1) start pi with `hc run --bg` and check `hc get <t>` for `reported: true` and a status; (2) in a fresh worktree, does pi's trust prompt show as `blocked`; (3) does `hc run` from a parent with `--label herdr.space=<new id>` give a new visible space while staying a child. Record the answers; the build-session decision depends on them.

## Notes
- 2026-12-13 user: 2026-12-12 probes run in a scratch git folder with pi 1.8.0. (1) pi reports status to hc natively: reported true, idle then done after its turn, with no Herdr hook or extension. (3) One hc run from the coordinator's terminal with --label herdr.space=<new id> gave a new visible space in the app while parent stayed t1. (2) Not reproduced: no trust prompt appeared in a fresh folder, so whether it shows as blocked is unknown. Side finding: plain pi fails to start (exit 1) because npm:pi-web-search conflicts with Omarchy's web-search extension over the web_search tool; the probe ran with pi -ne. hc wait --output did not match the reply text; status done was the reliable signal.
