# dot-vi4.3: Prior art for graph and progress views

Claim markers: **[V]** verified against the linked source this session; **[I]** my inference from verified facts; **[M]** from memory, not re-checked. Fetches were of READMEs and docs pages; I did not run any of these tools or view the screenshots themselves, so judgements about visual quality are [I] unless stated. No report file was written.

## 1. Herdr community boards

Platform constraint first: Herdr plugin panes can be placed as overlay, popup, split, tab or zoomed, and "native non-terminal plugin UI are not part of plugin v1" [V, [herdr plugins docs 0.9.5](https://herdr.dev/tui/docs/plugins/)]. A popup is "session-modal". The page does not say whether image protocols (kitty/sixel) work in panes; a search result said older pane-overlay graphics methods were removed in 0.9.3, which I did not confirm.

| Project | What it is | Dependencies shown? | Does well | Does badly |
|---|---|---|---|---|
| [miiraheart/herdr-beads](https://github.com/miiraheart/herdr-beads) (45 stars) | Rust/ratatui board over `bd`: List, Table, Kanban | Marker only: a red ⛔ on blocked beads, blockers listed in the detail pane [V] | Docked narrow sidebar or full popup; view switch keeps selection by id; `{`/`}` jump between groups; "`Esc` only backs out a layer, it never quits"; live updates from an event journal [V] | No graph, no ready view, no progress [V] |
| [Nulluminati/herdboard](https://github.com/Nulluminati/herdboard) | Kanban over markdown todo folders plus Linear | None described [V] | Cards are plain files; `s` starts a worktree and agent from the card, `R` review, `m` merge [V] | Status columns only; no dependency or progress model in the README |
| [nelsonPires5/herdr-board](https://github.com/nelsonPires5/herdr-board) (202 stars) | Kanban where columns are pipeline stages that launch agents | None; "blocked" means the agent is blocked [V] | Columns with auto/manual triggers and success/failure destinations; `o` jumps to the run's pane; compact layout for small terminals [V] | SQLite state under `~/.local/share`, not files; no task graph [V] |
| [shawnroos/herdr-linear-board](https://github.com/shawnroos/herdr-linear-board) | Fork of the above with Linear projects as tabs/columns/swimlanes | None [V] | Swimlanes; shows worktrees and live panes per issue [V] | Tied to Linear, which the user doesn't want |
| [smarzban/tsk](https://github.com/smarzban/tsk) (315 stars) | "one shared queue, a TUI for you, a CLI for them" | Blocked-with-reason only, no task-to-task edges [V] | Adaptive pane: narrow peeks, wide opens the task beside the board, `Enter` full screen; `ctrl+u` undo; quick capture key [V] | No dependencies, no progress [V] |
| [victorstein/herdr-plugin-pipeline](https://github.com/victorstein/herdr-plugin-pipeline) | Supervisor that drives beads tasks through research→merge | Yes: `--depends-on`, plus file-prefix locks (`blocked-on-files`); `hpipe next` prints claimable work then "one line per later dependency layer" [V] | Columns are **Needs you / Working / Done / Idle-queued**, organised by who owes the next move; cards show phase, time in phase and worker context %; `space` peeks at the worker [V] | Depends on beads and on `bv` for ranking; no graph view [V] |

Screenshots: herdboard [board.png](https://github.com/Nulluminati/herdboard/raw/main/docs/assets/board.png); herdr-board [overview](https://github.com/nelsonPires5/herdr-board/raw/main/docs/assets/readme/board-overview.png), [card detail](https://github.com/nelsonPires5/herdr-board/raw/main/docs/assets/readme/card-detail.png), [compact](https://github.com/nelsonPires5/herdr-board/raw/main/docs/assets/readme/compact-board.png); tsk [board in herdr](https://github.com/smarzban/tsk/raw/main/docs/images/board-in-herdr.png), [wide task page](https://github.com/smarzban/tsk/raw/main/docs/images/wide-task-page.png). The pipeline plugin has none in its README.

Takeaway [I]: the Herdr ecosystem has converged on "card = agent run", and the graph is unoccupied territory. The most transferable idea is the pipeline plugin's attention-first column, since in an agent-heavy workflow the scarce resource is the human.

## 2. beads and its viewers

**beads** ([gastownhall/beads](https://github.com/gastownhall/beads), 29.6k stars): "Distributed graph issue tracker for AI agents, powered by Dolt". It has `bd ready` ("List tasks with no open blockers"), `bd blocked`, `bd dep tree` (direction down/up/both), `bd graph`, `bd epic status`, and hierarchical ids (`bd-a3f8.1.1`) [V, README and [CLI reference](https://github.com/gastownhall/beads/blob/main/docs/CLI_REFERENCE.md)]. Dependency-blocked issues keep status `open`; blockedness is derived, not stored [V]. I could not read the `bd graph` flag details (the reference page truncated).

**beads_viewer / bv** ([repo](https://github.com/Dicklesworthstone/beads_viewer)) is the richest prior art for this ticket [V, README]:
- **Graph view (`g`)** is ego-centred: the selected issue's neighbourhood, blockers above and dependents below; "Press `Space` to reveal upstream and downstream edges beyond the immediate neighborhood". Lowercase `hjkl` selects nodes, `H`/`L` and `J`/`K` pan, `Enter` opens details.
- **Tree view (`E`)** is an indented parent-child hierarchy; `b` or `m` switches to a blocking-chain mode.
- **Kanban (`b`)** has card borders colour-coded by dependency state, and `s` cycles grouping.
- **Insights (`i`)** has panels for Bottlenecks, Keystones, Cut Points, Slack, Cycles and more, built on nine metrics (PageRank, betweenness, HITS, critical path, etc.). It defines critical path as "unweighted chain depth in tasks", with no durations.
- **Agent surface:** `--robot-triage`, `--robot-next`, `--robot-plan` (parallel tracks, each item listing what it `unblocks`); JSON on stdout only.
- **Progress:** sprint burndown with ideal vs actual burn rate, at-risk flags (`blocked_too_long` at 2+ days, `no_activity` at 4+ days), per-label health scores.
- **Export:** static site with a D3 force graph and "time travel" replay.
- Screenshots: [main](https://github.com/Dicklesworthstone/beads_viewer/blob/main/screenshots/screenshot_01__main_screen.webp), [insights](https://github.com/Dicklesworthstone/beads_viewer/blob/main/screenshots/screenshot_02__insights_view.webp), [kanban](https://github.com/Dicklesworthstone/beads_viewer/blob/main/screenshots/screenshot_03__kanban_view.webp), [graph](https://github.com/Dicklesworthstone/beads_viewer/blob/main/screenshots/screenshot_04__graph_view.webp).

What bv does badly [I]: the metric count is far beyond what one developer needs (an eight-term weighted impact score is hard to trust or explain), and the README is 287k characters. Two hard facts [V]: beads' own [community tools list](https://github.com/gastownhall/beads/blob/main/docs/community-tools.md) files it under stale as "not compatible with Dolt-based beads (v0.50+)", and its [LICENSE](https://github.com/Dicklesworthstone/beads_viewer/blob/main/LICENSE) says "no rights are granted to any Restricted Party", defined as OpenAI, Anthropic and anyone acting on their behalf, with "use" including executing and analysing.

**Other viewers** [V, same community list; descriptions only, not inspected]: [perles](https://github.com/zjrosen/perles) (TUI, query language with dependency traversal, [board screenshot](https://github.com/zjrosen/perles/raw/main/docs/assets/board.png)); [b9s](https://github.com/vanderheijden86/b9s) (k9s-style tree plus kanban with epic swimlanes); [BeadBoard](https://github.com/zenchantlive/beadboard) (web DAG with `@xyflow/react` + Dagre, blocked chains highlighted, agent liveness active → stale → evicted); [Bead Me Up, Scotty](https://github.com/brendan-appstart/bead-me-up-scotty) (epic progress bars plus dependency graph); [Beadbox](https://github.com/beadbox/beadbox) (epic tree progress bars); [Foolery](https://github.com/acartine/foolery) (dependency-aware wave planning); [beadcyte](https://gitlab.com/incytestudios/beadcyte) (Gantt projection). The list has roughly a dozen entries marked stale, which says viewers coupled to a moving storage format rot quickly [I].

**Common complaints about beads** (all [V] as quotes from the linked pages; anecdotal):
- Daemon and sync: "The daemon fails, syncing fails, and you're left with issues that exist in your local SQLite but not in git"; "Six steps of friction before doing anything productive" ([dev.to](https://dev.to/frr149/beads-is-dead-long-live-the-linear-cli-126f)). The author of `ticket` says each release got "slower and more frustrating to use" with the daemon "syncing the wrong things at the wrong times" ([HN thread](https://news.ycombinator.com/item?id=46487580)).
- Invasiveness: it writes AGENTS.md and git hooks; one user found "every git commit doesn't work"; a version-50 break pushed Dolt ([Rufus Pollock](https://rufuspollock.com/2026-02-23-issue-tracking-dilemma)).
- Weight and scope: Thoughtworks notes Dolt is now the only backend and that it has become heavier ([Radar](https://www.thoughtworks.com/radar/tools/beads)); HN commenters call it "a bit unwieldy" despite "great primitives", and cite jargon.
- The replacement pattern is consistent: markdown files with frontmatter plus `ready`/`blocked`/`dep tree` ([wedow/ticket](https://github.com/wedow/ticket), which avoids "a rogue background daemon mangling your changes"; [beans](https://github.com/hmans/beans)).

None of these complaints is about graph visualisation. The lesson for views [I]: read the files directly, keep no daemon, and don't couple to a storage format that might move.

## 3. Linear, GitHub, Jira

**Linear**
- Issue relations: blockers show with an orange flag under "Blocked by", blocked issues a red flag under "Blocks"; when the blocker resolves, the flag turns green and moves under Related [V via search snippet of [issue relations docs](https://linear.app/docs/issue-relations); the page itself returned 404 to my fetcher]. Linear has no issue-level graph view that I found [I].
- [Project dependencies](https://linear.app/docs/project-dependencies): lines between project bars on the timeline; "The blue line depicts a dependency that has not been violated" and red when violated; drag from a bar's end to create one; dragging a project bumps its chain [V]. [Screenshot](https://webassets.linear.app/images/ornj730p/production/09ba034e341bdc7d30000031f69b7d4760f58f01-1752x482.png?q=95&auto=format&dpr=2).
- [Project graph](https://linear.app/docs/project-graph): a burn-up. "A gray line shows you the project scope and how it has changed over time", separate started and completed lines, a red target-date line, and dotted optimistic/pessimistic projections with "a buffer of about ±40%"; in-progress issues count at a quarter; unestimated issues count as 1 point [V].
- [Cycle graph](https://linear.app/docs/use-cycles): same lines plus a dotted target line that "flattens over weekends" [V].
- Good: scope is drawn, so scope creep is visible and progress can't silently "drop". Bad for this use case: everything hangs off dates and velocity, which a solo developer with agents mostly doesn't have [I].

**GitHub**
- [Sub-issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues): up to 100 per parent, "up to eight levels" [V]. Projects have a Parent issue field (group and filter by it) and a Sub-issues progress field showing "how many sub-issues have been completed" [V, [docs](https://docs.github.com/en/issues/planning-and-tracking-with-projects/understanding-fields/about-parent-issue-and-sub-issue-progress-fields)].
- [Dependencies](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-issue-dependencies): blocked-by/blocking relationships; "Blocked issues are marked with a "Blocked" icon"; `gh issue` has `--blocked-by` flags and JSON fields [V]. No graph view is documented [V].
- Good: hierarchy and blocking are separate, simple primitives. Bad: blockedness is an icon; you cannot see or walk the chain.

**Jira Plans (Advanced Roadmaps)**
- [Dependencies view](https://support.atlassian.com/jira-software-cloud/docs/what-is-the-dependencies-report-in-advanced-roadmaps/): "displays work items as tiles with arrows", shows only items that have dependencies, with grouping and filters; "If the arrow turns red, this indicates that the dependency is off-track" [V].
- On the timeline, a dependency is drawn as a line or, when a line can't be drawn or the other end is outside the plan, as a badge: incoming on the left of the bar, outgoing on the right [V via search snippets of Atlassian docs].
- Bad: users report red lines reading as errors when they are only overlaps, and there is an open request to change the colour ([JPOSERVER-4296](https://jira.atlassian.com/browse/JPOSERVER-4296)) [V via snippet].
- Good ideas [I]: hide nodes with no edges from the graph view; fall back from a line to a left/right badge when the line would be unreadable.

## 4. Local and CLI trackers

- **Taskwarrior:** reports `blocked`, `blocking`, `unblocked`, `ready`, plus `burndown.daily/weekly/monthly`, `summary` and `ghistory` [V, [commands](https://taskwarrior.org/docs/commands/)]. Urgency gives `blocking` +8.0 and `blocked` −5.0, so `next` naturally floats unblockers [V, [urgency](https://taskwarrior.org/docs/urgency/)]. Graph visualisers are all Graphviz exporters to an image ([twdeps](https://github.com/nerab/twdeps), [taskgv](https://github.com/ssiegel/taskgv), [task2dot](https://pypi.org/project/task2dot/)); I found no interactive TUI graph [V via search]. Good: dependency-aware ranking in a flat list. Bad: the graph is a static PNG you can't act on.
- **Backlog.md** ([README](https://github.com/MrLesk/Backlog.md)): markdown tasks with YAML frontmatter. `backlog task flow` orders open work into steps where "Each later step waits for all its prerequisites"; ties are broken by how many tasks each unlocks; web UI has a Ready filter, a Flow view and milestone swimlanes [V]. This is the closest existing match to the user's data model, and its layered "flow" is the best non-graph presentation of a DAG I found [I].
- **ticket (`tk`)** ([README](https://github.com/wedow/ticket)): "Tickets are markdown files with YAML frontmatter"; `dep tree [--full]` where `--full` "disables dedup", `dep cycle`, `ready`, `blocked` [V]. CLI only.
- **git-bug** ([README](https://github.com/git-bug/git-bug)): bugs stored as git objects, with TUI and web UI; no dependencies, graph or progress views mentioned [V]. Not relevant beyond storage ideas.
- **beans** ([repo](https://github.com/hmans/beans)): markdown files, built-in TUI, generates a markdown roadmap [V]. README does not describe blocking relations.
- **todo.txt:** the format has projects, contexts and priorities but no dependency primitive [M]. Nothing to borrow for graphs.
- **org-mode:** `ORDERED` property makes "each of its TODO children is blocked until all earlier siblings are marked as done"; `org-agenda-dim-blocked-tasks` shows blocked entries "in a dimmed font or even made invisible" [V, [manual](https://orgmode.org/manual/TODO-dependencies.html)]. Statistics cookies `[2/5]` / `[33%]` on a headline update when a child changes state, optionally recursive [V, [manual](https://orgmode.org/manual/Breaking-Down-Tasks.html)]. Good: progress and blockedness live in the outline itself at near-zero visual cost.
- **Obsidian:** the Tasks plugin has `id`/`dependsOn` fields and `is blocked` / `is blocking` / `is not blocked` filters, but "It is not yet possible to visualise the relationships in any kind of graphical view" [V, [docs](https://publish.obsidian.md/tasks/Getting+Started/Task+Dependencies)]. The core [graph view](https://obsidian.md/help/plugins/graph) is force-directed; its useful part is the **local graph** with a depth slider ("Each level of depth will show notes connected to the notes revealed at the previous depth"), colour groups by query, and a creation-order time-lapse [V]. The global graph is the canonical hairball [I].

## 5. Graph presentation techniques

- **Layered (Sugiyama) layout:** cycle removal, layer assignment, dummy vertices for long edges, crossing reduction, coordinate assignment; from Sugiyama, Tagawa and Toda 1981. Crossing minimisation is NP-hard, so results are heuristic; Coffman–Graham layering caps the nodes per layer [V, [Wikipedia](https://en.wikipedia.org/wiki/Layered_graph_drawing)]. This is the right family for a task DAG because "depends on" reads as one direction [I].
- **dagre** ([wiki](https://github.com/dagrejs/dagre/wiki)): client-side JS; skeleton from Gansner et al.; `rankdir` TB/LR; rankers `network-simplex`, `tight-tree`, `longest-path`; Brandes–Köpf positioning [V]. **ELK layered** ([reference](https://eclipse.dev/elk/reference/algorithms/org-eclipse-elk-layered.html)): same phases with orthogonal edge routing, ports, and "full layout of compound graphs with cross-hierarchy edges" [V]. ELK is the better fit if epics are drawn as collapsible containers; dagre if they aren't [I]. Both are for a pixel surface (web or Omarchy), not a terminal.
- **Terminal DAG renderers** [V via search results, not tested]: [ascii-dag](https://lib.rs/crates/ascii-dag) (Rust, Sugiyama pipeline, no dependencies), [mermaid-ascii](https://github.com/AlexanderGrooff/mermaid-ascii) (Go), mmdflux, and [boxart](https://hex.pm/packages/boxart) for Elixir. Boxes-and-lines in a character grid get wide fast; a narrow docked pane will not hold more than a few nodes per layer [I].
- **`git log --graph` style:** one row per node, lanes on the left. `--graph` implies `--topo-order`, which avoids "showing the commits from two parallel development track mixed together"; `--graph-lane-limit` replaces overflow lanes with `~`; `--simplify-by-decoration` shows only "the big picture of the topology" [V, [git-log docs](https://git-scm.com/docs/git-log)]. Strengths: fixed row height, scrolls like a list, works at any width. Weakness: lanes suit long chains, and many short cross-edges become spaghetti [I].
- **Tree plus cross-edge outline:** cargo tree prints each node's subtree once; repeats are marked `(*)` ("have been de-duplicated"), with `--invert` for reverse dependencies and `--depth` to limit [V, [cargo tree docs](https://doc.rust-lang.org/cargo/commands/cargo-tree.html)]. `tk dep tree` and bv's tree-with-blocking-mode do the same. This is the cheapest readable DAG rendering in a terminal [I].
- **Focus + context:** Nx's graph has focus on one project, proximity control, group-by-folder, composite nodes ("represent a set of projects in the same folder") that expand in place, and tracing a path between a chosen Start and End [V, [Nx docs](https://nx.dev/docs/features/explore-graph)]. Obsidian's local graph and bv's graph are the same idea. Shneiderman's mantra, "overview first, zoom and filter, then details-on-demand", is the usual framing [M; the PDF would not parse].
- **Grid as an alternative to a graph:** Airflow pairs a Graph view ("Each node represents a task. Edges show the dependencies") with a Grid view where "Each row represents a task, and each column represents a Dag run" [V, [Airflow UI docs](https://airflow.apache.org/docs/apache-airflow/stable/ui.html)]. A compact state matrix is often more useful day to day than the node-link drawing [I].
- **Critical path:** "the sequence of project network activities that adds up to the longest overall duration"; it needs a duration for each activity [V, [Wikipedia](https://en.wikipedia.org/wiki/Critical_path_method)]. Without estimates you only have the longest chain by count, which is what bv computes. Label it "longest chain", not "critical path" [I].
- **Frontier highlighting:** the ready set (open, all blockers closed) is the only part of the graph that is actionable; every dependency-aware tool here exposes it as a list (`bd ready`, `tk ready`, Taskwarrior `ready`, Backlog.md step zero) [V]. None draws it as the visual emphasis of a graph [I].
- **Collapsing epics / swimlanes:** Nx composite nodes, ELK compound nodes, b9s and Backlog.md swimlanes, Jira grouping [V as features]. Collapsing needs edge roll-up: an edge into a hidden child becomes an edge into the collapsed epic [I].
- **PERT/Gantt:** Linear's and Jira's timelines are Gantt-with-dependency-lines and both depend on dates [V]. Without dates, a Gantt degenerates into the layer view, which is better drawn as layers [I].
- **Minimap:** none of the terminal tools surveyed has one; it appears in pixel graph canvases [I]. In a terminal, a breadcrumb plus layer index does the same job.

## 6. Progress presentation

- **Burn-up with scope line** (Linear project and cycle graphs): scope, started, completed over time [V]. Better than burn-down when scope changes daily, which it does when agents file tickets [I].
- **Burndown and at-risk flags:** Taskwarrior's burndown reports; bv's ideal vs actual burn rate and `blocked_too_long` / `no_activity` flags [V]. The staleness flags are more useful solo than the chart [I].
- **Cumulative flow:** stacked bands per status over time; a widening band marks a bottleneck [M; the Atlassian page returned 404]. Applicable if statuses include review or needs-human, since that band shows whether the human is the bottleneck [I].
- **Epic progress in place:** org cookies `[2/5]`, GitHub's sub-issues progress count, Beadbox's epic tree progress bars [V].
- **Blocked / ready / done strip:** bv's kanban colours and `bd status` counts by state including ready and blocked [V]. No tool shows it as a single segmented bar per epic; that is cheap to draw in a terminal or a desktop bar widget [I].
- **Unlock counts:** Backlog.md breaks ties by "how many tasks each one unlocks"; bv's `highest_impact` is "the actionable issue with the most downstream unblocks"; Taskwarrior weights blocking at +8 [V]. A direct count plus a transitive count is explainable in one line; a PageRank blend is not [I].
- **Attention-based progress:** the pipeline plugin's Needs you / Working / Idle columns with time-in-phase per card [V].

## 7. Keyboard walkthrough patterns

- Selection vs pan split: bv uses lowercase `hjkl` to move between nodes and uppercase to pan [V].
- Expand on demand: bv `Space` reveals edges beyond the neighbourhood; bv tree `l`/`h` expand/collapse, `o` expand all, `Z` collapse all [V].
- Group jumps: herdr-beads `{`/`}` between status groups, `1`..`9` to a group, `gg`/`G` [V].
- Peek, then open, then full screen: tsk `l` peek, `Enter` full, `Esc` back [V]. Pipeline plugin `space` peeks at the worker pane, `enter` stages it under the board [V].
- Jump to the live agent: herdr-board `o` jumps to the run's pane [V].
- Layered escape: herdr-beads "`Esc` only backs out a layer, it never quits" [V]; this matters because Herdr popups are session-modal [V].
- Lens switch that keeps selection: herdr-beads keeps the selected bead id across List/Table/Kanban [V].
- Path tracing: Nx Start/End path trace [V].
- Missing everywhere [I]: a "next ready" key that moves the cursor along the frontier, a back-stack for walking edges (like jump lists), and "follow blocker to root cause" (walk up to the first open, unblocked ancestor).

## 8. Design principles

1. **Ready frontier is the home view.** Open the tool on what can be started now, ranked by unlock count, with a "needs you" group above it. Evidence: every tool exposes `ready`; the pipeline plugin's column model.
2. **Never draw the whole graph by default.** Show an ego neighbourhood with adjustable depth, and expand on request. Evidence: bv graph, Obsidian local graph, Nx focus.
3. **Blocked is derived, not a status.** Compute it from `blocked_by` and show it as a marker or dimming on the ticket wherever it sits. Evidence: beads keeps blocked issues `open`; herdr-beads marker; org-mode dimming.
4. **Hierarchy and blocking are two different edge types with two different drawings.** `parent` is indentation; `blocked_by` is an arrow, a marker or a layer. Evidence: GitHub and Linear separate them; bv's tree has two modes.
5. **Rows before boxes in a terminal.** Prefer outline and lane renderings with fixed row height over box-and-line canvases; a Herdr view is a TUI and may be a narrow dock. Evidence: Herdr plugin v1 limits; herdr-beads and tsk adaptive layouts.
6. **One layout direction, stable positions.** Blockers always on the same side, order stable across refreshes while agents mutate files, selection kept by ticket id. Evidence: bv's above/below convention; herdr-beads selection persistence.
7. **Progress is counts on the structure, plus one honest chart.** Put `[done/total]` and a segmented done/running/ready/blocked bar on every epic row; keep a single burn-up with a scope line. Skip velocity projections until there is history. Evidence: org cookies, Linear's graph.
8. **Explainable ranking.** "Unblocks 3 (7 downstream)" on the row. No composite scores. Evidence: Backlog.md and Taskwarrior versus bv's eight-weight score.
9. **Same computation for humans and agents.** The view's frontier, layers and unlock counts should come from the same CLI output agents consume as JSON. Evidence: bv robot flags, Backlog.md `--json --watch`, `hpipe next`.
10. **Files are the source; no daemon.** Read the markdown tickets, watch the directory, hold no second store. Evidence: the beads complaints.

## 9. Three view concepts to prototype

**A. Frontier outline** (Herdr TUI; works docked narrow)
- Epic tree by `parent`, each epic row carrying `[4/9]` and a segmented status bar.
- Children indented; `blocked_by` shown as right-aligned markers (`⛔ dot-12` when blocked, `→3` for unblocks 3). A ticket blocked across epics appears once; other mentions are `(*)`-style references you can jump through.
- Blocked rows dimmed; ready rows bright; rows with a live agent show the pane and time in state.
- Keys: `j/k` rows, `h/l` collapse/expand, `n`/`N` next/previous ready, `gb` go to blocker, `gd` go to dependents, `Ctrl-o` back, `o` jump to the agent's pane.
- Answers: "what's the state of everything and where am I blocked?" Risk: cross-epic edges are only markers, so long chains are hard to see.

**B. Focus walk** (Herdr TUI, popup or tab; the "visually work through" view)
- Three columns: blockers on the left, the focused ticket in the centre with its detail, dependents on the right. Depth 1 by default; `Space` expands a side one more level.
- `h`/`l` walks along an edge and re-centres; `j/k` chooses among siblings; a breadcrumb shows the path walked; `r` walks up to the root open blocker; `n` jumps to the best ready ticket.
- A one-line footer shows layer position ("wave 2 of 5") and "closing this unblocks N".
- Answers: "why is this blocked, and what does finishing it free up?" Risk: no overview, so pair it with A or C rather than shipping it alone.

**C. Wave board with progress strip** (TUI in a wide pane, or a pixel version as an Omarchy panel)
- Columns are dependency layers from a longest-path layering of open tickets: wave 0 is ready or running now, wave 1 becomes ready when wave 0 closes, and so on. Rows are epics (swimlanes). Done work collapses into a count at the left.
- Cards show state colour and unlock count; selecting a card highlights its direct blockers and dependents in neighbouring columns instead of drawing all edges.
- Header: a burn-up sparkline with scope line, and counts for ready / running / blocked / needs you. The same header data could feed a small Omarchy bar widget.
- Answers: "how much is left, what can run in parallel, and what's the longest chain?" Risk: layer assignment shifts when tickets close, so animate or mark moves, and keep row order stable.

If only one can be built first, B is the least available elsewhere and the closest to the stated want; A is the most generally useful day to day [I].

## 10. Pitfalls

- **Hairball:** force-directed whole-graph views (Obsidian global graph, bv's static D3 export) look impressive and answer nothing. Layer the DAG and limit scope instead.
- **Redundant edges:** if A blocks B blocks C and A also blocks C, draw only the first two (transitive reduction), or the picture fills with noise.
- **Fake critical path:** without durations it is only the longest chain. Don't present it as a schedule.
- **Red overload:** Jira's red dependency lines get read as errors. Reserve the alarm colour for things that need the human (cycles, a blocker with no owner, a stalled agent).
- **Metric soup:** bv's insights panels are the cautionary example. Each number shown should change what you do next.
- **Kanban as the only lens:** status columns hide order; every Herdr board has this problem. A "blocked" column also hides which ready work exists.
- **Layout jitter:** agents change files constantly. Re-laying out on every write destroys the mental map; batch refreshes, keep order stable, and never move the cursor.
- **Modal traps:** a Herdr popup is session-modal, so a walkthrough you want open beside agents should be a split or tab, not a popup.
- **Wide boxes in narrow panes:** box-drawing DAG renderers need width. Test at 40 columns.
- **Date-driven charts without dates:** Gantt, velocity projections and target lines need estimates and calendars the workflow doesn't have.
- **Cycles and dangling references:** `blocked_by` in hand-edited files will contain cycles and ids of missing tickets. The view must show these as explicit problems, not hang or silently drop them.
- **Coupling and licences:** don't depend on bv (licence rider, and already incompatible with current beads). Reimplementing the ideas from the public description is a different matter from copying its code; if in doubt, work from the generic sources in section 5.

## Gaps in this research

- I did not view any screenshot or run any tool, so visual-quality claims are inferences from documentation.
- Not read: `bd graph` flags, bv's last 87k characters of README, Linear's issue-relations page (404 to my fetcher; facts come from a search snippet), the Atlassian cumulative-flow page, Shneiderman's paper.
- Not checked: whether image protocols work inside Herdr panes, and what surfaces an Omarchy shell plugin offers beyond the local skill's description (bar widget, popup card, keyboard-driven panel in QML). Both decide whether concept C can be pixel-drawn and are worth a short probe before design.
- todo.txt, Obsidian Kanban and taskwarrior-tui were not fetched.
