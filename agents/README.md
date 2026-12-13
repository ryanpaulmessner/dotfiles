# Agent rules

Files that steer coding agents and live outside `~/.config`. `task dot:symlink` links them into place.

| Here | Linked at | What it is |
| --- | --- | --- |
| `dev-root/AGENTS.md` | `~/dev/AGENTS.md` | Shared instructions for every repo under `~/dev`. `CLAUDE.md`, `GEMINI.md` and `.cursorrules` there are links to it. |
| `claude-hooks/` | `~/.claude/hooks` | Claude Code's global safety hooks. Their tests are in the skills repo (`pi/house-guard/test.ts`). |

Edit the files here; the linked paths show the same content.

## Merge approval (off by default)

Only Ryan should enable this after confirming cutover. The switch is an empty file at
`~/.config/docket/require-merge-approval`. Create the directory and file to enable it; remove the file to disable it.
Without the file the hook skips the check.

Ask in the repo where you'll run the merge. Replace the ticket and URL:

```sh
docket question new --ticket app-1 --kind confirm --title 'Merge PR?' \
  --ask 'Merge this pull request?' --recommend yes --evidence https://github.com/example/project/pull/42
```

The hook reads `docket question ls --json` in the tool's working directory (or the directory in a leading
`cd DIR &&`). A `confirm` must be `answered` with `answer: "accept"` and list the exact GitHub PR URL as evidence.
Written replies and past answers don't count. `--repo` changes the target, not the question store.

Use a literal URL or number. For a number without `--repo`, the hook asks `gh repo view --json url` for the repo.
If lookup fails, supply the full URL. Branch names, implicit targets and ambiguous commands are blocked.
This checks literal `gh pr merge` calls, not aliases, scripts or direct API calls. Approval covers the PR, not a commit.
