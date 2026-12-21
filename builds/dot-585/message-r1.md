# Message r1: dot-585

Review passed everything else. The coordinator's probe (25 forms, unlinked repo) found two real pushes still allowed, the same as on master, because the command name is computed:

- `$(echo git) push origin main:main`
- `g=git; $g push origin main:main`

The brief says a push whose words the walker cannot resolve is refused. Refuse a call whose command name contains an expansion (`\0` in its strict word) when a later literal word is `push`, with the existing form refusal. Keep `echo "git push ..."` and other quoted text allowed.

Add both as tests that fail first. Commit with the message `fix(hooks): refuse pushes through a computed command name (dot-585)`. Rerun the focused tests and `task -C 4 ci:run` with /opt/homebrew/bin first on PATH, then append `## Round r1` to the same report with the SHA and results, and send the report path again.
