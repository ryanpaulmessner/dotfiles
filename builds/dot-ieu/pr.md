## Summary

The shell guard matched the word `rm` anywhere in a command, so it refused messages, ticket text and commit messages that merely mentioned it, while missing real deletions hidden in `sh -c`, `eval`, command substitutions and a leading backslash. It now parses the command and judges command words.

```diff
 agents/claude-hooks/block-dangerous-shell.sh
-  two sed exemptions and a word-boundary grep over the raw text
+  parse with the pinned shfmt (Bash, then zsh); for every simple command, including those inside
+  substitutions, pipelines, loops and functions:
+    refuse a bare rm, also behind sh/bash/zsh -c, eval, xargs, env, sudo, doas, command, exec, nohup,
+    time, nice, timeout, watch, parallel, ssh remote strings, and find -exec/-execdir/-ok/-okdir
+    allow text inside a quoted argument to any other program
+    unparseable in both dialects: refuse
   unchanged: /usr/bin/rm allowed; git's remove allowed without --force; hc and docket dep forms allowed
 scripts/claude-hooks.py
+  registration and --check (so task doctor too) require shfmt, like jq
```

## Try it

Live on merge (the hooks run from the main checkout). In a Claude or pi session: `hc send <terminal> "use git rm on that file"` goes through; `sh -c 'rm x'` is refused.

## Evidence

- **Before / after**, 41-case comparison against master's script with inert hook input: 30 verdicts unchanged, 11 changed. Two were wrong refusals of quoted text (a terminal message, an echo) and are now allowed. Nine were deletions master let through (`ssh host "rm x"`, `watch`, `parallel`, `time "rm"`, `nice`, `timeout`, `doas`, `find -exec sh -c`, `find -okdir "rm"`) and are now refused. Nothing master refused as a real command is now allowed.
- Round 1 had two defects found in review and fixed: `find ... -exec rm {} +` had become allowed, and zsh-only syntax in a command containing the letters (as in "confirm") was refused. The coordinator's ten probes now give the expected verdicts, about 0.13 s per command.
- `python3 -B -m unittest discover -s agents/claude-hooks`: 75 tests, OK; every earlier test unchanged. `task ci:run`: `✅ All CI checks passed`.
- **Not verified:** a live session (changes on merge); macOS. Out of reach by design: command names built at run time, aliases, and wrappers the guard does not know.

## Merge Danger

**Door:** two-way

**Blast Radius:** agents

The guard now needs `shfmt` at run time. If it cannot run, any command containing the word is refused for every Claude and pi session until it is fixed from a human terminal; commands without the word are unaffected.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
