## Summary

Merge upstream through `5203a03` so the dispatch recheck watcher can run as a launchd agent on this Mac (dot-j7b).

```text
services/dispatch-recheck/   watcher as a launchd agent (macOS) or systemd unit (Omarchy), with its own PATH
task dot:dispatch-recheck-enable, task doctor check, recheck service tests in ci:run
guards                       the fallback protects the newer docket records; a short docket answer is topped up
```

Every upstream commit is included. Two conflicts, resolved to keep this fork's layout:

- `AGENTS.md`: the fork's Checks wording, with the recheck service tests added to `ci:run`.
- `taskfiles/ci.yml`: upstream's `dispatch-recheck:test` added once to the fork's `ci:run` deps.

One Mac fix: the agent's PATH could put an asdf or mise shim folder first. `~/.cargo/bin` and `~/.local/bin` now come
first and shim folders after, so the agent runs this Mac's `docket` and `hc`.

## Evidence

- **Before:** with `docket` found through a shim, the rendered PATH started with the shim folder.
  **After:** it starts with `~/.cargo/bin` and `~/.local/bin`. Two new tests failed first and pass now.
- Rendered in a scratch home with a stubbed `launchctl`: `plutil -lint` passes under macOS Bash 3.2 and Homebrew
  Bash, and the interpreter is Homebrew Python 3.14. `task doctor` reports "not installed" without failing.
- `task ci:hooks`, `task ci:run`, `task ci:fmt:check` and `git diff --check` pass.

Not tried: loading the agent. That is your step after merge.

## After merge

Once the skills coordinator confirms `recheck.py` is installed, from a terminal in your logged-in desktop session:
`task dot:dispatch-recheck-enable`, then `task doctor`.

## Merge Danger

**Door:** two-way. Revert the merge commits; an enabled agent is removed with `launchctl bootout`.

**Blast Radius:** moderate. Guards and task checks change for every session; the agent runs only after you enable it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
