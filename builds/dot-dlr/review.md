# Review: dot-dlr

Author and reviewer: coordinator (self-build, no independent review).

Built after dot-fdn, which changes the same guard file. All 383 hook tests pass.

## Standards

- The shell rule reuses the guard's existing list of coordinator commands. It adds no second list.
- One Herdr lookup per shell command, shared by the role check and the build check.
- No open findings.

## Spec

- **Who counts as a build:** a session with a `ticket` label, unless it also has `scratch=1` or `role=issue-chat`.
- **Shell:** pushes, pull request creation, editing and merging, launch and close-out commands are refused. `docket`
  status, hold and step commands are refused only when they name a ticket in the build's own checkout, so builds can
  still try docket commands in scratch repos.
- **Files:** edits in the main checkout are refused, except in `builds/<ticket>/`. This also applies to a separate ticket
  repo, which is recognized by its `builds/<ticket>/` folder.
- Commits, notes, reports, helper terminals and messages stay allowed.
- **Linked repos:** a build's push or publish there was already refused. It now gets the build message instead. A build could
  publish from an unlinked repo before, and now cannot.

## Risk

- A failed Herdr lookup refuses these commands and main checkout edits, with a message to retry. Edits in the build's
  own worktree need no lookup.
- A build started in the main checkout may edit it, because it has no other place to work.
- **Not covered:** shell commands that write files, Codex `apply_patch`, and ticket ids held in shell variables. The
  written build rules still apply to those. `AGENTS.md` lists these gaps.
