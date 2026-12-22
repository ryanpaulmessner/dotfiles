# Brief: dot-apt

## This build
- Ticket: dot-apt
- Coordinator: Herdr terminal t5cb
- Worktree: ~/dev/dot-apt-identity-timeout on fix/dot-apt-identity-timeout
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dot-apt-identity-timeout
- Base: 7d3c177b231a74d607c73623246663413f0db64f
- Report: ~/dev/dotfiles/builds/dot-apt/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When the guard can't read a coordinator's Herdr identity in time, the coordinator gets a refusal that says so and says to retry, not owner chat's "coordinator-only" message. A coordinator is no longer misread just because a configured Herdr machine is unreachable, if the lookup can avoid waiting on it.


## Read first
- `AGENTS.md` in the repo root (sections "Claude shell hook" and "Checks").
- The ticket: `docket show dot-apt`.
- `agents/claude-hooks/role_commands.py` (the check around lines 127-141: `unknown` falls into the owner-chat refusal).
- `agents/claude-hooks/coordinator.py` (`probe`, `identity`: the `hc get` and `hc ls --label role=... --json` calls with `timeout=2`).
- `agents/claude-hooks/test_roles.py` for the existing stubbing pattern.
- `hc --skill` and `hc ls --help` for listing options (for example, limiting the listing to this machine).


## Tickets
dot-apt

## Skills
Use `tdd` at the guard's public seam: the check that `role_commands.py` returns, driven through `test_roles.py` with a stubbed probe. Red first: a live coordinator whose listing probe times out gets the new "identity unknown; retry" refusal; owner chat still gets "coordinator-only"; a coordinator with a working probe passes its hold commands. For part 2, probe hc for real before changing the call (rule 9 in the root AGENTS.md): run `hc ls --label role=coordinator --json` while `hc machine ls` shows a machine unreachable, and time it. my_mac is currently unreachable on this machine. Record what you measured in the report.


## Decisions already made
- Keep failing closed: unknown identity still refuses. Only the message and, if the probe shows a cause, the lookup change.
- `conflict` keeps its current wording.
- No retry loop inside the guard beyond what fits its 15-second budget.


## Scope and boundaries
Allowed: `agents/claude-hooks/role_commands.py`, `agents/claude-hooks/coordinator.py`, their tests (`test_roles.py`, `test_stalled_go.py` if the identity change touches it), and the "Claude shell hook" paragraph of `AGENTS.md` if the refusal wording is documented there. Off-limits: `agents/claude-hooks.json` (registrations), `~/.claude/settings.json`, Herdr's own config, other hook scripts. Sibling build running now: dot-t1g (refuse `hc kill` on an unreported build), which may also edit `role_commands.py` and `test_roles.py`. Keep your edits to the identity and refusal paths so the two merge cleanly. Hook edits are live in `~/.claude/hooks` only after merge; don't edit the linked live copies.


## Browser checks
None


## Design
None: nothing a user sees changes


## Done when
- The three cases above pass in `test_roles.py`. If part 2 changed the listing call, a test or a recorded probe shows identity resolving while a machine is unreachable.
- The report states what the hc timing probe showed and why the lookup was or wasn't changed.
- Gates, in order: `task ci:run`, then `task ci:hooks`. Both pass. A `ci:hooks` skip line for node or the skills checkout is not a pass: report it.
- Small: yes.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-apt --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dot-apt-identity-timeout. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
