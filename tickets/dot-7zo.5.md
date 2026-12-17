---
id: dot-7zo.5
title: "Do ticket files and the offline foreman CLI stay as the tracker while the factory is parked?"
type: decision
status: closed
priority: 2
parent: dot-7zo
blocked_by: ["dot-7zo.3"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "ticket files stay; offline foreman verbs only, as an interim; a new local tracker replaces them (map dot-vi4)"
---

## Question

The services are stopped but 'foreman new/show/close/check' still work from tickets/. Keep that as the tracker and strip only service-facing instructions, or move tickets elsewhere too?

## Notes
- 2026-12-12 user: "I don't want agents to try to connect to foreman or post cards or interact with it." Settled: no service calls, no board cards. Still to decide here: whether the offline `foreman` binary writing `tickets/` counts as interacting with it, and if so what keeps ticket files valid (hand edits, a small script, or another tracker).
- 2026-12-12 user: beads tried and disliked; Linear available but unwanted. Open to expanding scope: either a new fast local tracker in a systems language such as Zig, Omarchy-native, or foreman pivoted to ticketing only; agent to judge. Wants: works with Warp's Open Factory Spec, a task dependency graph, visual working-through of tasks, integration at the Herdr or Omarchy level, good progress visualizations, and a heavy design pass first.
- 2026-12-12 research (web): Open Factory Spec v0.1 (github.com/warpdotdev/open-factory-spec, SPEC.md, MIT) defines a factory as files: factory.yaml, workers, stages, automations, runners, scorers, and a blueprint graph of stages with human gates; exactly one worker has workerRole foreman. It has no ticket, task-status or dependency entity, no protocol and no conformance section; issue trackers are mentioned only as a source of work. Community Herdr ticketing is mostly beads plugins for the old multiplexer; none for the app.
- 2026-12-12 agent recommendation (not yet confirmed by user): keep the tickets/ markdown format as the contract; build a small new core that reads and writes it, with views as a Herdr mod and/or Omarchy plugin; leave foreman parked rather than pivot it.
- 2026-12-13 user: 2026-12-12 user confirmed all three: the tracker is its own map (dot-vi4); until it exists agents may use only the offline foreman ticket verbs, with every service instruction stripped from skills; Open Factory Spec compatibility is the work-source handoff plus an optional stage field.
