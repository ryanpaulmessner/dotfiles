## Summary

Lesson from 2026-12-20: an agent filed a docket question asking the owner to approve opening an issue on Herdr's public project, for a gap the agent couldn't close itself. The owner wants such gaps solved or accepted on our side, not routed upstream through them. The shell guard now refuses that question.

```diff
 check(command)
   ...
   if steps and unsafe_step(...):       refuse_step
+  if herdr_upstream_question(...):     refuse_upstream_question
 ...
+refusal: "Solve it in docket or the skills, or record the gap on the ticket;
+          do not ask the owner to request it upstream."
```

The guard matches only the parsed `--title` or `--ask` (either flag spelling, case-insensitive) of `docket question new` or `docket-cli question new`. The match is wording that proposes opening, filing or requesting an issue or feature on Herdr. The same text in `hc send`, `docket note`, other flags or `--help` passes. `AGENTS.md` gains one line.

Tickets: dot-80t

## Evidence

Nothing to try by hand: filing a real question would create an owner ask. The tests run the hook on fixture commands.

- **Before:** `test_dangerous_shell -k HerdrUpstreamQuestions` failed on every incident variant (`0 != 2`). The incident title in `--title`, the same proposal in `--ask` and the `--title=` form were all allowed.
- **After:** `test_dangerous_shell.py` ran 41 tests and `test_git_limits.py` ran 12, all passing. Allowed fixtures: a design question about the offline icon, a Herdr keybinding question, another project, quoted messages and non-title flags.
- Gates at `8214101`: `nice -n 19 task --concurrency 4 ci:hooks` and `nice -n 19 task --concurrency 4 ci:run` both exited 0.

## Merge Danger

**Door:** two-way

**Blast Radius:** guard

This is a wording heuristic scoped to one incident. It can only refuse a `docket question new` whose title or ask names Herdr. Other commands are unaffected.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
