## Summary

Stop the shell guard refusing message text that mentions a push (dot-585). The push rule matched the raw command
text, so a commit message, a quoted terminal message or a docket note describing a push was refused.

```diff
 shell guard, push rule
-  grep the whole command text for the push words
+  check only executed words, in the shfmt walker
+  a computed command name followed by the push word -> refused
+  shfmt missing -> the old grep check, as before
```

The accepted form and the refusal messages are unchanged.

## Evidence

- **Before:** a commit whose message describes a push was refused; `/usr/bin/git`, `sh -c`, `bash -c`, `eval` and
  computed-name pushes were not checked at all.
  **After:** quoted text passes, and all of those pushes are refused. New tests failed first.
- Coordinator probe, 25 commands in an unlinked repo: every real push refused, every quoted mention allowed.
- `task ci:hooks` (255 tests) and `task ci:run` pass.

The other Git rules (hard reset, forced clean, forced branch delete, broad checkout) still match quoted text; that
is dot-snb.

## Merge Danger

**Door:** two-way. Revert the commits.

**Blast Radius:** moderate. The shell guard checks every agent Bash call; a mistake could refuse ordinary commands or
let a push through.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
