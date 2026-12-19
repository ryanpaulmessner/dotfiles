## Summary

The shared `~/dev` instructions and this repo's AGENTS.md now carry your 2026-12-19 rule: in a repo still on foreman tickets, the first work is moving it to docket.

```diff
-Other repos with `tickets/` keep foreman's ticket verbs until cutover.
+A repo still on foreman tickets: its first work is migrating it to docket, before anything else.
```

ui-o-matic's line still says it uses foreman tickets, and adds that any new work there starts by moving them to docket. It doesn't announce a move, which keeps it consistent with your 2026-12-17 "no ui-o-matic ever" on epic dot-7zo.17. Skills' foreman retirement (sk-k6c) depends on this.

Tickets: dot-7zo.17.2

## Evidence

Nothing to try: instructions only. They take effect for agents once merged, since `~/dev/AGENTS.md` links to `agents/dev-root/AGENTS.md`.

- `rg -n foreman AGENTS.md agents/dev-root/AGENTS.md` shows only the two move-first rules, ui-o-matic's status and the existing retired-`coord` line.
- ui-o-matic still has `.foreman` and `tickets/`, and no docket config. dotfiles installs no foreman binary; only a comment mentions it.
- Gate: `task ci:run` passes.

## Merge Danger

**Door:** two-way. Revert the commits.

**Blast Radius:** every agent reading `~/dev/AGENTS.md`. An agent starting work in a foreman repo will propose moving it to docket first.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
