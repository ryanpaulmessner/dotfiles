---
id: dot-ttt.12
title: "Read the health of all seven drives"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:task"]
created: 2026-11-22
closed: 2026-11-22
close_reason: "All seven drives pass SMART with no bad sectors; hard disk and oldest SSD are old, so neither should hold a sole copy"
---

## Question

Needs root and a package install, so the user runs it: install smartmontools and read SMART data for each drive. Record which drives are healthy enough to hold the only copy of anything. The oldest SSD and the hard disk are the ones in doubt.

Evidence: `~/Documents/omarchy-migration/inventory.md`.

## Notes
- 2026-11-22 claude: Done 2026-11-22 (user ran smartctl; output kept outside the repo). All seven drives report PASSED with zero reallocated, pending or uncorrectable sectors and zero media errors. Age: the hard disk has about 65,000 power-on hours and the oldest small SSD about 86,000; the 1TB SATA SSD 65,000; the 2TB SATA SSD 51,000; the 1TB NVMe 40,000 with a non-zero error-log count but no media errors; the Windows NVMe 7,000 and 2% used. Not interpreted: the 2TB SATA SSD's wear indicator has an odd normalized value. No drive is ruled out, but the hard disk and the oldest SSD should not hold the only copy of anything long-term. No long self-test was run.
