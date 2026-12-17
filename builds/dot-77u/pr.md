## Summary

Make agents' questions reach Docket even from a project Docket doesn't list (dot-77u). Until now the Stop hook told
those agents to file a question where the owner would never see it.

```text
agent ends its turn on a question
  project listed in Docket     -> same reminder as before
  project not listed           -> file it in the first listed checkout and name this project in the title
  no usable checkout listed    -> no reminder, the question stays in chat
  config missing or unreadable -> same reminder as before
```

For an unlisted project, filing in that project no longer counts. Filing in a listed checkout, or citing an open
question there, does.

## Evidence

- **Before:** an unlisted project got the standard reminder, and an invisible filing satisfied it.
  **After:** it is sent to a listed checkout. The new tests failed first, then passed.
- All 214 guard tests pass. A separate review replayed 16 Stop events through the hook, and all matched.

Not tested in a live session, because that would file a real question.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** small. At worst an agent gets one extra reminder in a turn.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
