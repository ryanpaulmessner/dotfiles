## Summary

The owner guard read every quoted string in a script that also wrote a file as a possible destination, so a build writing a report whose text mentioned `questions/` or `tickets/` was refused. It now parses Python with `ast` (never runs it) and looks at what is actually written.

```text
check(command)
  heredoc or -c script, direct or piped into the interpreter
    Python parses
      known write call          -> its path operand is the destination
      print, read, str methods  -> ignored (report text passes)
      any other call            -> its literal operands are destinations
      os.system / shell string  -> undetermined
    not Python, or does not parse -> undetermined
  undetermined AND the script names a record location
    -> refuse: "The guard could not tell where this script writes. ..."
  destination is a record -> refuse with the existing wording
```

Top-level `steps/` is now protected like `questions/`. `block-dangerous-shell.sh` maps the new exit status 3 to the new message.

## Try it

After merge the hooks are live from the main checkout. In a build session, write a report with one Python command whose text mentions `questions/x.md`: it should pass. `python3 -c "open('questions/q.md','w')"` in a docket repo should still be refused.

## Evidence

- **Before:** `Path('builds/demo/report.md').write_text('questions/x.md and tickets/y.md; docket go --owner')` in a quoted heredoc returned 2, `Owner action or unclear target`.
  **After:** returns 0 (`DocketOwner.test_report`).
- Coordinator review found the first pass let through four real record writes that master refuses (a script piped into `python3`, `shutil.copytree`/`copy2`/`symlink_to`, a harmless write followed by `shutil.rmtree('questions')`, and `f=open; f(...)`). Round 2 (ca98aad) refuses all of them, plus `rmtree`, `makedirs`, `truncate`, `rmdir`, `os.system` and `subprocess.run` on a record path, which master lets through today. Coordinator probe through the hook with the test fixture: 14 write cases return 2, `print('questions/q.md')` returns 0.
- `python3 -B -m unittest discover -s agents/claude-hooks`: 62 tests, OK. `task ci:run`: `✅ All CI checks passed`. Both re-run by the coordinator on ca98aad.
- **Not verified:** the live hook after merge; non-Python scripts are refused conservatively whenever they name a record. This is a literal-text check, not a sandbox: values computed at run time are not followed.

## Merge Danger

**Door:** two-way

**Blast Radius:** agents

Every Claude Code and pi shell command passes through this guard. A false refusal blocks a build until it uses the file tool; a false allow lets a script write a docket record. Reverting the commit restores the old behaviour.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
