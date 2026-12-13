# Design pack: Herdr workspace

Spec: `docs/specs/herdr-workspace.md` · Drawn at: dotfiles `f954eae`, skills `5db2b62` · Legend: green =
added, amber = changed, red = removed

## Data

Skipped: the spec changes no table or column. It adds and removes files only (tracked Herdr config,
skills, scripts).

## State

One machine is touched: a build session as the coordinator sees it.

### Now

From: the exit codes of `skills/dispatch/scripts/pi-wait` and the launch in `pi-window`, skills repo at
`5db2b62`. The coordinator learns a build's state only by polling tmux scrollback every 5 seconds.

```mermaid
stateDiagram-v2
    [*] --> Launched: "pi-window opens a tmux window"
    Launched --> Waiting: "pi-wait starts polling"
    Waiting --> Done: "marker line seen (exit 0)"
    Waiting --> Limited: "usage limit text seen (exit 5)"
    Waiting --> Blocked: "trust prompt seen (exit 6)"
    Waiting --> Idle: "screen unchanged 600 s (exit 7)"
    Waiting --> Exited: "pi exited line seen (exit 3)"
    Waiting --> TimedOut: "deadline passed (exit 4)"
    Waiting --> Gone: "window missing (exit 2)"
    Blocked --> Waiting: "coordinator types into the pane"
    Idle --> Waiting: "coordinator types into the pane"
    Limited --> Waiting: "coordinator switches model"
    Done --> [*]: "close-out, window killed"
```

### Proposed

Not yet model-checked. The `statechart` skill is user-invoked, so this diagram is the spec's state table
drawn as written, with every state and event new or changed. Run `/statechart` on the table and rules in
the spec to check them; a rule that breaks is a gap in the spec.

```mermaid
stateDiagram-v2
    classDef added fill:#1f5f2f,stroke:#7bc77b,color:#ffffff
    classDef changed fill:#6b4a12,stroke:#e0a84a,color:#ffffff
    [*] --> Launching: "hc run returns"
    Launching --> Working: "first message sent"
    Launching --> Failed: "first message not sent"
    Working --> NeedsCoordinator: "blocked status, or question received"
    Working --> NeedsCoordinator: "done status with no report"
    NeedsCoordinator --> Working: "coordinator sends an answer"
    Working --> Reported: "report received and file exists"
    Reported --> InReview: "coordinator starts close-out"
    InReview --> Working: "review returns findings"
    InReview --> Closed: "review passes, commit authorized"
    Working --> Failed: "error, exit or usage limit"
    NeedsCoordinator --> Failed: "error, exit or usage limit"
    Failed --> Working: "coordinator continues it"
    Failed --> Closed: "Ryan abandons it"
    Closed --> [*]: "terminal removed"
    class Launching,NeedsCoordinator,Reported,InReview,Failed added
    class Working,Closed changed
```

What changes:

- Removed: the polled states `Idle`, `TimedOut` and `Gone`, and the printed done marker.
- Added: `Reported` (a pushed message plus an existing report file), `In review` and `Needs coordinator`.
- Changed: `Blocked` and the idle-with-a-question case merge into `Needs coordinator`; `Limited` and
  `Exited` merge into `Failed`.
- What fires each event: Herdr's reported status (`working`, `blocked`, `done`, `error`, exit) arrives as a
  note typed into the coordinator; a report or question arrives as an `hc send` message from the build;
  answers, close-out and abandon are coordinator actions.

Rules to check (from the spec): a build never pushes; a build in `Needs coordinator` is raised to Ryan in
the same turn; `done` without a report is not `Reported`; the terminal is removed only from `Closed`; one
build per worktree; a failed build is not silently restarted beyond the usage-limit rule.

Formal check: not recommended. The machine guards no money, permissions or shared data.

## Flows

### Dispatch, question, report, close-out

```mermaid
sequenceDiagram
    actor Ryan
    participant C as Coordinator (Claude Code in Herdr)
    participant HC as herdr-core (hc)
    participant App as Herdr app
    participant B as Build (pi in a worktree)
    participant T as tickets/ and builds/
    Ryan->>C: "build ticket X"
    C->>T: resolve brief and report paths, write the brief
    C->>HC: hc run --bg, builder template, labels ticket and space
    HC->>B: start pi with the brief as first message
    HC-->>C: address, first message sent
    Note over C,B: Build: first message sent (Launching to Working)
    App-->>Ryan: new space for the build, status working
    B->>HC: hc send coordinator "question"
    HC->>C: message tagged from the build
    Note over C,B: Build: question received (Working to Needs coordinator)
    C->>Ryan: the question, in chat
    Ryan->>C: answer
    C->>HC: hc send build "answer"
    Note over C,B: Build: coordinator sends an answer (Needs coordinator to Working)
    B->>T: write report at the briefed path
    B->>HC: hc send coordinator "report path"
    HC->>C: message tagged from the build
    Note over C,B: Build: report received and file exists (Working to Reported)
    C->>C: close-out checks (In review)
    C->>Ryan: findings, then the exact push commands
    C->>HC: hc kill, hc rm
    Note over C,B: Build: review passes (In review to Closed)
    App-->>Ryan: the build's space is gone
```

### Failure path that matters most: a build stops without reporting

```mermaid
sequenceDiagram
    actor Ryan
    participant C as Coordinator
    participant HC as herdr-core (hc)
    participant B as Build
    B--xHC: pi hits a usage limit, errors or exits
    HC->>C: note typed into the coordinator (error or exit)
    Note over C,B: Build: error, exit or usage limit (to Failed)
    C->>HC: hc read build, last lines
    alt usage limit and the policy allows a fallback model
        C->>HC: hc send build, switch model and continue
        Note over C,B: Build: coordinator continues it (Failed to Working)
    else anything else
        C->>Ryan: what happened, the last lines, options
        Ryan->>C: continue or abandon
    end
```

## UI

Skipped: the spec changes no page. The Herdr app's own sidebar and spaces show builds unchanged; no
layout, mod or key is added.

## Not drawn

- Whether pi's trust prompt reaches Herdr as `blocked` is unknown (not reproduced in the probe). Spec
  acceptance check 7 settles it during the build.
