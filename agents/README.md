# Agent rules

Files that steer coding agents and live outside `~/.config`. `task dot:symlink` links them into place.

| Here | Linked at | What it is |
| --- | --- | --- |
| `dev-root/AGENTS.md` | `~/dev/AGENTS.md` | Shared instructions for every repo under `~/dev`. `CLAUDE.md`, `GEMINI.md` and `.cursorrules` there are links to it. |
| `claude-hooks/` | `~/.claude/hooks` | Claude Code's global safety hooks. Their tests are in the skills repo (`pi/house-guard/test.ts`). |

Edit the files here; the linked paths show the same content.
