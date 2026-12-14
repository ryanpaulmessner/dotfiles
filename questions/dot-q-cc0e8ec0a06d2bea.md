---
{
  "id": "dot-q-cc0e8ec0a06d2bea",
  "ticket": "dot-8d6",
  "title": "Should pi coordinators get the stalled-Go check too?",
  "kind": "choice",
  "options": [
    "Claude Code only: build the Stop hook for Claude coordinators and leave pi alone",
    "Both: also add the same check for pi coordinators in the same ticket",
    "Claude Code now, pi as a follow-up ticket"
  ],
  "recommendation": "Claude Code only: every coordinator today runs in Claude Code, and pi sessions here are builds, which the hook excludes anyway",
  "asked_by": {
    "name": "dotfiles",
    "address": "t16s"
  },
  "status": "answered",
  "created": "2026-12-14T15:36:46.523685356Z",
  "answered": "2026-12-14T15:36:53.378784344Z",
  "answer": {
    "pick": [
      "Claude Code only: build the Stop hook for Claude coordinators and leave pi alone"
    ]
  }
}
---

dot-8d6 adds a Claude Code Stop hook that blocks a coordinator from ending a turn while Go tickets have no build, hold or ask. The ticket says to ask you first whether pi coordinators need the same check. Which scope do you want?

## Evidence
- "tickets/dot-8d6.md (Ask first); agents/claude-hooks/recorded-asks.py is the existing Claude-only coordinator Stop hook"

## History
- {"at":"2026-12-14T15:36:53.378784344Z","action":{"pick":["Claude Code only: build the Stop hook for Claude coordinators and leave pi alone"]}}
