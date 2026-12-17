## Summary

```diff
- At turn end every coordinator in a checkout was held for the whole repo's stalled Go work,
- so an initiative coordinator and the repo coordinator would both be told to clear each other's queue.
+ An initiative coordinator (Herdr label scope=<epic id>) is held only for stalled work under its epic.
+ The repo coordinator is held only for the rest, and gets an initiative's work back when its coordinator exits.
```

`stalled-go.py` asks docket `stalled --json --scope <epic>` for an initiative coordinator, and `--scope repo` for
the repo coordinator while a live initiative coordinator (or an unreadable peer) shares the checkout. With no
initiative coordinators it makes exactly today's call. `go-state.py` already scopes itself from `HC_TERMINAL_ID`.
Coordinators are still held on every turn with findings; only the global coordinator remembers what it already
reported, and that is unchanged. The open-question reminder (`recorded-asks.py`) is unchanged.

## Try it

Nothing to run until an initiative coordinator can be started. Then: give Go on a ticket under that epic and
leave it unlaunched. The initiative coordinator is told about it at turn end and the repo coordinator is not.
Close the initiative coordinator and the repo coordinator is told instead.

## Evidence

**Before:** with stand-in Herdr and docket, both coordinators were held for both epics' tickets, and an
unreadable peer silenced the repo coordinator.

**After**, the branch's Stop output with stalled work under epics A and B:

```
A and B live, A's coordinator:   block  demo-1
A and B live, B's coordinator:   block  demo-2
A and B live, repo coordinator:  allow
A gone, B's coordinator:         block  demo-2
A gone, repo coordinator:        block  demo-1
```

- Docket receives `--scope A`, `--scope B`, `--scope repo`; with no initiatives, plain `stalled --json`.
- Coordinator's own check against the real Herdr: in this checkout (no initiative coordinators) the branch and
  the live hook give the same Stop output.
- No extra Herdr calls per turn end: the hook reuses the identity lookup it already makes.
- `task ci:hooks` (192 tests) and `task ci:run` pass.

**Not verified:** a real initiative coordinator (none running yet), macOS.

## Merge Danger

**Door:** two-way. Revert restores repo-wide reminders for every coordinator.

**Blast Radius:** turn-end reminders for coordinators on this machine once the main checkout syncs. A scope
mistake could silence a reminder; with no initiative coordinators running, behaviour is identical to today.
It never blocks chat and adds no registered commands; nothing to re-register or restart.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
