---
id: dot-wl0
title: "Shell hook refuses 'hc rm $t' in a loop as a bare rm"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "hc rm with a variable argument passes; real rm in the same positions is still refused; tests through the hook, in the gate."
---

Reported by the skills coordinator 2026-12-13 and reproduced: block-dangerous-shell.sh allows 'hc rm t130' but refuses 'for t in a b; do hc rm $t; done' with 'bare rm is blocked'. The exemption for hc's terminal-removal subcommand only accepts a literal terminal name, so a shell variable as the argument falls through to the rm rule.

## Acceptance
- [ ] 'hc rm' with a variable argument ($t, ${t}, quoted) passes; a real rm in the same positions is still refused.
- [ ] Cases are tests through the hook.
