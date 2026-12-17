---
{
  "id": "dot-q-814be57e2e64bdc3",
  "ticket": "dot-o0t",
  "title": "Turn on the ask-reminder hook in Claude settings?",
  "kind": "choice",
  "options": [
    "A. I add the entry to ~/.claude/settings.json after 47 merges, then check it in a scratch coordinator session before relying on it",
    "B. You add it yourself; I give you the exact entry",
    "C. Not yet: first find out whether any Claude hook is registered, and report"
  ],
  "recommendation": "C. Not yet: first find out whether any Claude hook is registered, and report",
  "asked_by": {
    "name": null,
    "address": "t1"
  },
  "status": "answered",
  "created": "2026-12-14T00:54:19.604154928Z",
  "answered": "2026-12-14T00:55:39.706777034Z",
  "answer": {
    "pick": [
      "A. I add the entry to ~/.claude/settings.json after 47 merges, then check it in a scratch coordinator session before relying on it"
    ]
  }
}
---

The reminder hook for coordinators is built (dotfiles pull request 47) but does nothing until it is registered in ~/.claude/settings.json, which is your live Claude config and not in the dotfiles repo. The entry is a Stop hook running: python3 -I $HOME/.claude/hooks/recorded-asks.py, timeout 5 seconds.

It has only been tested with fixture transcripts, never against a real Claude Stop event. The risk of a bad Stop hook is a session that will not end its turn; it honours the stop_hook_active flag to prevent that.

Related finding: the build could not find where the other Claude hooks (dangerous shell, sensitive commit, owner guard) are registered. Your Claude settings files have no hooks section at all. Pi runs them through its house-guard extension; for Claude Code I could not confirm they run. I tried one harmless probe and the auto mode classifier refused it, so I stopped.

## Evidence
- "builds/dot-o0t/report.md"
- "dot-o0t"

## History
- {"at":"2026-12-14T00:55:39.706777034Z","action":{"pick":["A. I add the entry to ~/.claude/settings.json after 47 merges, then check it in a scratch coordinator session before relying on it"]}}
