# Review: dot-j7b at cafd8ef

Coordinator review of the upstream merge resolution and the fork's fix commits.

## Standards

- AGENTS.md keeps the fork's Checks, Git hooks, Agent hooks and Claude commit hook wording; upstream's recheck
  service tests are added to the `ci:run` line. No machine paths in tracked files.
- Round 1 fixed one finding: `dispatch-recheck:test` was listed twice in the `ci:run` deps (`cafd8ef`).

## Spec

- Upstream merged through 5203a03 with a normal merge commit, so d88640e and the dot-fhe stop timeout are in. No
  upstream commit left out.
- Mac fix `05010ce`: shim folders no longer go first on the launchd agent's PATH; `~/.cargo/bin` and `~/.local/bin`
  come first. Two tests failed first. The `*/shims/*` match covers asdf and mise.
- The agent was rendered in a scratch home with a stubbed `launchctl`; `plutil -lint` passes under Bash 3.2 and 5.
  Nothing was loaded or written to `~/Library/LaunchAgents`.
- Checked here: `service.sh doctor` prints "not installed" and exits 0, so `task doctor` does not fail before enabling.

## Risk

- After merge, enabling is an owner step from a logged-in desktop terminal, after the skills coordinator confirms
  `recheck.py` is installed. The upstream note about the shim fix goes to the desktop coordinator after merge.
- One flaky `test_recorded_asks` failure on the first commit attempt; it passed alone and on retry. Watch it.

Findings: Standards 1 (fixed), Spec 0, Risk 0 blocking.
