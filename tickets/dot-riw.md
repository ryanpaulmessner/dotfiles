---
id: dot-riw
title: "Herdr copy-on-select overwrites a fresh screenshot on the clipboard"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Owner answered 'ignore' on dot-q-c0721078bd4c9846 (2026-12-20): no Herdr report, no local change."
---

## For you
After taking a screenshot (Print), a click with a tiny drag in a Herdr pane copies the selected characters and replaces the screenshot on the clipboard, so Ctrl+V pastes text instead of the image.

Seen 2026-12-20: both 13:00 screenshots reached the clipboard as image/png, then the clipboard held two box-drawing characters owned by herdr-app. Setting copy_on_select to false in config/herdr-app/settings.json was tried and removed the same day because it stopped select-to-copy in Herdr panes.

## How to check
Take a screenshot with Print, click into a Herdr pane, press Ctrl+V: an image attachment appears. Drag over text in a pane and paste elsewhere: the text is pasted.

## Visual change
No

## Notes
- 2026-12-20 docket: Backlog: Created without an approved epic
- 2026-12-20 user: Owner 2026-12-20: the paste trouble is in Herdr panes on the work_mac remote. Herdr docs: Ctrl+V (terminal.paste_image) into a remote terminal uploads a local clipboard image and pastes its path; with no local image the key goes to the remote program, which reads the Mac's own clipboard. Ctrl+Shift+V (terminal.paste) pastes local clipboard text. Not reproduced; ssh to work_mac from the agent shell is refused.
- 2026-12-20 user: Owner chose: report to Herdr (dot-q-c0721078bd4c9846). Coordinator drafted it with herdr-app feedback on 2026-12-20; it sends only when the owner clicks Send in Herdr's feedback window. dot-riw waits on a Herdr fix; nothing changes locally.
- 2026-12-20 user: Owner reopened dot-q-c0721078bd4c9846 at 20:08Z; owner step to send the Herdr report withdrawn. The draft stays unsent in Herdr's feedback window until the owner sends or discards it.
