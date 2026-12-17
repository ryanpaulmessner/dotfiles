# Review of dot-rrf at ce8542f

Accepted. No open findings.

## Standards

Scope holds. One task, `ci:push`, reuses the existing tasks, and lefthook stays the only hook runner.

## Spec

I ran the seven quick checks in a disposable clone of the branch. All pass on the clean tree, and each failed on a fault
I planted: YAML, shell, Lua style, Lua syntax, spelling, Brewfile and installer. `ci.yml` keeps 11 jobs and only
`workflow_dispatch`. The builder proved the secrets, Taskfile and guard test checks the same way.

Two GitHub jobs never checked anything. EditorConfig only installed its tool. ShellCheck's file search failed and the
job still passed. ShellCheck runs locally. EditorConfig is a separate task that fails on 439 existing errors.

## Risk

- Pull requests will have no checks. The close-out tool accepts an empty list, and Docket's code rates such a pull
  request as mergeable. Neither has been seen live yet.
- Each push takes about five and a half minutes longer here, including pushes of one small commit.
- `git push --no-verify` skips everything, and nothing on GitHub would notice.
- lefthook updates the hooks shared by all worktrees by itself. The new hook exits 0 in trees without this change.
- Not tested on Omarchy.
