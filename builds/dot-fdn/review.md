# Review: dot-fdn

Author and reviewer: coordinator (self-build, no independent review).

Merges upstream master at e363a1cf. Four files conflicted: the GitHub workflow, `AGENTS.md`, `taskfiles/ci.yml` and `tickets/dot-apt.md`.

## Standards

- Upstream's code is kept as written where possible, so later merges stay small.
- The fork's lint tasks are kept where both sides had one. Upstream's Taskfile check is added.
- No open findings.

## Spec

- **Docket declaration:** upstream's version stays and the fork's is removed. Upstream's reads the settings keys the
  installed Docket reports; the fork's used a fixed sample. The file has the same path and content.
- **Order:** install and sync register the Claude, Codex and Pi guards before declaring. In upstream's order, a
  declaration error would stop the run before the guards are registered.
- **Stopping a build:** upstream's refusal names `loop_record.py event`, which the installed dispatch skill does not
  have. The refusal now prints the exact line to add, with a blank reason that is refused until it is filled in.
- **Workflow:** the fork's GitHub workflow stays and still runs only by hand.
- `AGENTS.md` now says that a command is refused when `shfmt` fails.
- `task claude:hooks` also checks that `commit_words.py` and `link_guard.py` are present.

## Risk

- Stopping an unreported build now needs a written reason. A build whose brief or folder cannot be found is refused,
  with the reason named.
- `task docket:install` on macOS now runs Docket's own installer. It was not run here.
- Omarchy paths were not run on an Omarchy machine.
