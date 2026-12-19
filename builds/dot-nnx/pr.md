## Summary

`task codex:hooks` and its doctor check now report a Codex app server that dies at startup as "codex app-server exited". Before, the error was sometimes a bare broken pipe instead. That timing difference made `test_broken_app_server_fails` fail about one run in fifteen, and every commit in this repo runs that test. It has already failed dot-qlz's publish twice.

```diff
 AppServer.send(message)
-  write request; flush
+  try: write request; flush
+  except BrokenPipeError:   # the server died and closed its input first
+    raise ValueError("codex app-server exited during <method>")
```

Tickets: dot-nnx

## Evidence

Nothing to try by hand: you'd only see this when Codex's app server crashes at startup.

- **Before:** on master, `test_broken_app_server_fails` failed 1 of 15 runs with `'app-server exited' not found in '…/.codex/hooks.json: [Errno 32] Broken pipe'`. dot-qlz's gate log had the same failure.
  **After:** 0 failures in 60 runs. The full `test_codex_hooks.py` suite passes.
- A test that reproduces the broken pipe every time wasn't feasible: a fake server that closes its input and then waits still lost the race. The existing test, run repeatedly, is the evidence.
- The commit's hooks ran `task ci:run` and passed.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** only the error message `task codex:hooks` and doctor print when the app server dies. It also stops the flaky failure in every commit's `ci:run`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
