---
id: dot-vi4
title: "Local ticket tracker with dependency graph views"
type: epic
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:map"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "design approved 2026-12-12 and handed off to docket; implementation tracked in the docket repo. README needs no update: no reader-facing change in dotfiles (accepted in question dot-q-b15e0c431288af4b)"
---

## Destination

An approved spec (tight-spec format) with a full design pack, plus build tickets, for a fast local ticket tracker: a small systems-language core over the existing tickets/ markdown files that computes the dependency graph and ready frontier, with views integrated into the Herdr app and/or the Omarchy desktop that let the user work through tasks visually and see progress. The design pass comes before any build.

## Notes

- User direction, 2026-12-12: beads tried and disliked; Linear unwanted; foreman stays parked and is not pivoted. The core is written in Rust (user decision, replacing the earlier Zig suggestion). Wants it lightning fast, focused and Omarchy-native, with a heavy design pass first.
- The tickets/ markdown-with-frontmatter format already used in seven repos is the contract; no migration unless a decision here says so.
- Open Factory Spec compatibility means: the tracker is a work source a factory can pull from, plus an optional stage field on tickets. Writing dispatch as a factory blueprint belongs to the Herdr map's build-sessions decision.
- Until this tool exists, agents may use only the offline foreman ticket verbs (new, show, ready, update, note, close, dep, check, tree, doc path). Never service verbs.
- This map lives in the dotfiles tracker until the tool has its own repo.
- Sibling map: Herdr becomes the agent workspace; foreman factory parked (dot-7zo). Its reports in builds/dot-7zo.*/report.md are inputs, especially the foreman CLI verb table in builds/dot-7zo.3/report.md.
- The tool owns the document structure: prescribed paths per ticket, agents funnelled into them, documents shown beside their ticket (user, 2026-12-12).
- No database and no always-on daemon load: the user dropped beads because Dolt bogged the machine down.
- Skills to consult: domain-modeling, design-pack, statechart, prototype, ux-critique, ui-patterns, ux-laws, dataviz, omarchy-make-plugin, omarchy-make-app, writing-for-agents (the agent-facing command surface), codebase-design.
- Subagents cannot write report files: research agents return the report as text and the session saves it.
- Agents must not run beads_viewer or copy its code: its licence excludes Anthropic and OpenAI and anyone acting for them.

## Decisions so far

- The tool is named docket (user, 2026-12-12), in its own repo under ~/dev/utils/; commands keep the foreman verb names plus `graph` and `stage` ([What is it called, where does it live, and what commands do agents use?](tickets/dot-vi4.9.md))
- [What is the data model: fields, statuses, types and dependency kinds?](tickets/dot-vi4.7.md): current files kept unchanged plus one optional stage field; a short list of quirks fixed
- [Which surfaces host the views?](tickets/dot-vi4.8.md): one Herdr app mod for dashboard, graph and task page; build state read live from Herdr; Omarchy app only as fallback
- [What is the fixed document structure, and how are documents tied to tickets?](tickets/dot-vi4.13.md): the existing builds/, notes/, docs/specs and docs/adr layout, owned and enforced by docket
- [What did beads and the foreman board get wrong, and what must this tracker do every day?](tickets/dot-vi4.6.md): beads was too heavy (Dolt); wanted are a dependency view, a what-is-building dashboard, a DAG with live node states, per-task drill-down and a fixed document structure tied to tasks
- [Which Rust skills and guardrails does the tracker repo adopt?](tickets/dot-vi4.12.md): adapt leonardomso/rust-skills, the strict lint gate, and a global commit-hook rule guarding the lint config
- [Which widely used Rust skill sets and lint guardrails keep agent-written Rust honest?](tickets/dot-vi4.11.md): none is heavily used; adapt one checked skill set and rely on a strict lint gate, a config floor check and a differential test against the current tool
- Core language is Rust (user, 2026-12-12; recorded on [What is it called, where does it live, and what commands do agents use?](tickets/dot-vi4.9.md)): chosen over the Zig recommendation to try Rust and to lean on its type checker
- [What does the tickets/ format and the offline foreman CLI guarantee today?](tickets/dot-vi4.1.md): 14 required frontmatter keys and one canonical write form that 846 of 943 real tickets already match; a list of quirks the rewrite must settle; every git hook calls `foreman check` by name
- [What do good dependency-graph and progress views look like in existing tools?](tickets/dot-vi4.3.md): none offers a walkable graph; show neighbourhoods and layers, never the whole graph; three concepts to prototype (frontier outline, focus walk, wave board)
- [Is Zig the right language for the core, and what would it be built on?](tickets/dot-vi4.5.md): yes if pinned and dependency-free, at the cost of a porting pass about twice a year; 3,000 tickets read in about 4 ms against 276 ms today; Rust is the fallback
- [What can a Herdr app mod, an Omarchy shell plugin and an Omarchy app each draw and do?](tickets/dot-vi4.2.md): all three can run the CLI and watch files; a Herdr mod integrates best but its edge drawing and zoom are unproven; an Omarchy app is the certain but costly fallback
- [What does the Open Factory Spec need from a work source?](tickets/dot-vi4.4.md): nothing formal; a ready query or event surface, write-back commands and a tracker-owned stage field are enough, and no local runtime exists
- [What do the graph and progress views look like and how do you move through them?](tickets/dot-vi4.10.md): prototype accepted and in interim use; layered right-angle graph, dashboard, questions screen with evidence and answer cards that reply to the asking session, drawer for ticket text and documents; questions are first-class records with history

- [Can a standalone Rust window (GPUI) replace the Herdr mod as docket's view?](tickets/dot-vi4.14.md): yes; views are a native GPUI window inside docket (docket ui), no database or service; this replaces the Herdr-mod part of the surfaces decision

## Not yet specified

- A drawing probe for the graph in a Herdr mod: stroked bezier edges at about 50 nodes, pan and zoom by recomputed geometry. Becomes part of the views prototype once surfaces are chosen.
- Cutover: replacing the foreman verbs in skills, AGENTS.md blocks, git hooks and the seven repos' registry.
- Live updates: file watching, and how views stay current while agents edit tickets.
- Cross-repo rollup: one view over every tracked repo, or one repo at a time.
- Acting from a view: claiming a ticket, or starting a Herdr build from a graph node.
- How the optional factory stage field is set and shown.
- Packaging: Arch package, mise, or a dotfiles task.

- Viewing state charts inside the tool (user: possible later addition).

## Out of scope

- A factory runtime or Open Factory Spec interpreter.
- Cloud sync, accounts or multi-user features.
- Syncing with Linear, GitHub Issues or beads.
