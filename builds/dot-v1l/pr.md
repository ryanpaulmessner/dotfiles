## Summary

When the guard refused a pull-request merge, it told the agent to file a docket question titled "Merge PR?". The rule is the opposite: approval comes only from Approve on docket's Pull requests screen. This changes the advice text; which merges are allowed is unchanged.

```diff
 agents/claude-hooks/merge-approval.py
-  every refusal: "Ask in the command's repo: docket question new ... --title 'Merge PR?' ..."
+  unclear target or chained command: "run this command alone: gh pr merge <number> --merge --repo <owner/name>"
+  no approval on record:             "Only the owner can approve this PR by selecting Approve on docket's
+                                      Pull requests screen. Do not ask for approval."
+  approvals unreadable:              "Could not read merge approvals for <url>." plus the same line
 agents/README.md             # the paragraph that showed the question command now states the rule
 AGENTS.md                    # hook section matches
```

## Try it

Live only after merge (the hooks run from the main checkout). Then an agent that chains a merge with other commands sees the "run this command alone" advice instead of a question command.

## Evidence

- **Before:** `Ambiguous repository. Run the merge separately in its repo.` followed by the `docket question new ... 'Merge PR?'` line, on all three refusal paths.
  **After:** the messages above; a test fails if any refusal output contains a docket question command.
- The approval lookup and its predicate are untouched; existing allow and refuse tests are unchanged and pass.
- `python3 -B -m unittest discover -s agents/claude-hooks`: OK (re-run by the coordinator, who read the diff). `task ci:run`: `✅ All CI checks passed`.
- **Not changed:** the owner's root `AGENTS.md` and the Herdr spec still say approval may come from "questions or chat"; replacement wording is proposed to the owner separately.

## Merge Danger

**Door:** two-way

**Blast Radius:** agents

Message text only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
