# Agent rules

Files that steer coding agents and live outside `~/.config`. `task dot:symlink` links them into place.

| Here | Linked at | What it is |
| --- | --- | --- |
| `dev-root/AGENTS.md` | `~/dev/AGENTS.md` | Shared instructions for every repo under `~/dev`. `CLAUDE.md`, `GEMINI.md` and `.cursorrules` there are links to it. |
| `claude-hooks/` | `~/.claude/hooks` | Claude Code's global safety hooks. Their tests are in the skills repo (`pi/house-guard/test.ts`). |

Edit the files here. The linked paths show the same content.

## Keep local Claude hooks

If `~/.claude/hooks` is a real directory, keep it in place. Back up the current user settings and local
hooks before registration. From the main checkout, create a separate link only if that name is unused.

```sh
ln -s "$PWD/agents/claude-hooks" "$HOME/.claude/docket-hooks"
task claude:hooks
agents/claude-hooks/hook-python.sh scripts/claude-hooks.py --check
```

The registrar keeps the local commands and adds two Bash guards, one file guard and two Stop hooks under
the separate link. Check both sets of commands before restarting Claude Code. Restoring the saved settings
undoes registration. Keep the link until all sessions using those settings have ended.

Pi loads a single hook directory. Its default stays unchanged. Setting `HOUSE_GUARD_HOOKS_DIR` for a
test selects the test directory alone. Review coverage of local policies before changing that default.

## Merge approval (off by default)

Only Ryan should enable this after confirming cutover. The switch is an empty file at
`~/.config/docket/require-merge-approval`. Create the directory and file to enable it; remove the file to disable it.
Without the file the hook skips the check.

Only the owner approves a merge by selecting **Approve** for that PR on docket's **Pull requests** screen.
Agents never ask for merge approval. Get the full SHA with `gh pr view <number> --repo <owner/name> --json headRefOid`.
After approval, run `gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>` alone. Never use `--auto`.

The hook runs `docket pull show URL --json` in the one checkout in docket's `repos` whose GitHub origin
matches the PR. Watch-only repos cannot merge. Docket checks that the PR is open and the owner approved
its current head. The hook accepts only a successful version 1 response for the exact URL and pinned SHA
with `approved: true` and `reason: owner_approved` or `records_only`. A changed or unrecorded head needs fresh approval.
Docket returns `records_only` for a pull request changing only `tickets/` into the work branch of a project with
`records_merge = true`, once its required checks pass. That response must have `approved_at` null or absent;
one with an owner time is refused as unexpected.

Use a literal URL or number. For a number without `--repo`, the hook asks `gh repo view --json url` for the repo.
If lookup fails, supply the full URL. Branch names, implicit targets and ambiguous commands are blocked.
This checks literal `gh pr merge` calls, not aliases, scripts or direct API calls.
