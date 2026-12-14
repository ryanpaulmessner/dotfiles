## Summary

Follow-up to pull request 66. Two of the owner's own documents said a pull request may be approved through "the Herdr questions view or chat", which is how agents came to file merge questions. The owner accepted this rewording (dot-q-b655bfdfc536d16e).

```diff
 agents/dev-root/AGENTS.md       # the root rules file
-  Merge a PR only after I approve that PR (Herdr questions view or chat).
+  Merge a PR only after I select Approve for that PR on docket's Pull requests screen. Never ask for merge approval.
 docs/specs/herdr-workspace.md
-  A PR is merged only after Ryan approves that PR, in the Herdr questions view or in chat.
+  A PR is merged only after the owner selects Approve for that PR on docket's Pull requests screen. Agents never ask for merge approval.
```

## Try it

Read the "Frequent PRs, protected main" bullet in `agents/dev-root/AGENTS.md`.

## Evidence

- **Before / after:** the two sentences above; three lines changed in two files, nothing else.
- A search of tracked non-record files finds no other instruction to approve pull requests through a question or chat. Left alone on purpose: the general line in the Herdr spec that "questions and approvals happen in chat" (not about pull requests).
- `task ci:run`: `✅ All CI checks passed`.

## Merge Danger

**Door:** two-way

**Blast Radius:** agents

Chat approval of a merge is no longer described as valid anywhere agents read.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
