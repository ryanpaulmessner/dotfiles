## Summary

Run the checks locally instead of on every GitHub push and pull request (dot-rrf).

```text
git commit -> task ci:run    as before, about 90 seconds
git push   -> task ci:push   new: every former CI check, about 5.5 minutes
GitHub CI  -> only when started by hand from the Actions tab
```

| Former CI job | Local command | When |
| --- | --- | --- |
| Secrets | `task dot:leaks` | push |
| YAML, shell, Lua syntax | `ci:yaml:lint`, `ci:shell:lint`, `ci:lua:lint` | commit and push |
| Lua format, spelling, installer | `ci:lua:format`, `ci:codespell`, `ci:installer:lint` | push |
| Brewfile | `ci:brewfile:lint` | push, macOS only |
| Taskfile | `task --list` | push |
| Claude guards | `ci:hooks` | push, with a subset at commit |
| EditorConfig | `ci:editorconfig:lint` | by hand only |

- `task doctor` checks that all three Git hooks are installed.
- The Brewfile and Lua syntax checks could never fail on GitHub. The local versions can.
- Two GitHub jobs passed without checking anything: EditorConfig only installed its tool, and ShellCheck's file search
  failed. ShellCheck runs locally. EditorConfig stays out of the push checks because 439 existing errors fail it.

## Evidence

- **Before:** every pull request waited for 11 GitHub jobs, including a macOS job that was cancelled when no runner was free.
  **After:** `ci.yml` has only `workflow_dispatch`, so a pull request starts none.
- Each local check failed on a planted fault and passed once it was removed.
- The full pre-push hook passed on a clean tree in 5m23s.

Not tested: Omarchy, and starting CI by hand, which needs this on master first.

## Merge Danger

**Door:** two-way. Restore the two triggers.

**Blast Radius:** moderate. Nothing on GitHub checks a push made with `--no-verify`. Pushes need `uv` and Python 3.14 or
newer first on PATH, and take about five and a half minutes longer.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
