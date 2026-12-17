---
id: dot-om7.1
title: "Detect Omarchy and bootstrap it from setup.sh"
type: feature
status: closed
priority: 2
parent: dot-om7
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["omarchy"]
created: 2026-11-21
closed: 2026-11-22
close_reason: "detect-os reports PLATFORM=omarchy; ./setup.sh ran end to end on Omarchy (exit 0), 2026-11-21"
---

installer/lib/detect-os.sh sets PLATFORM=unsupported for anything but macOS/Ubuntu, so setup.sh exits. Add PLATFORM=omarchy (detect the omarchy CLI / /usr/share/omarchy, not bare Arch), installer/platforms/omarchy.sh (install go-task with the system package manager, then `task pacman:sync`), and the setup.sh case. installer/lib/shared.sh clones asdf over SSH unconditionally: skip that on Omarchy.

Check: `./setup.sh` reaches `task install` on Omarchy; detect-os output unchanged on Ubuntu/macOS.
