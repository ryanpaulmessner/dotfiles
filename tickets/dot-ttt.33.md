---
id: dot-ttt.33
title: "Omarchy setup creates the Postgres role for the user"
type: task
status: closed
priority: 2
parent: dot-ttt
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "task install:postgres-role creates the role when missing (owner's terminal, sudo) and is a no-op here; doctor warns when missing; tests and task ci:run pass."
---

## Problem
Reported by the skills coordinator, 2026-12-13: on this Omarchy machine Postgres had no role for the login user (psql: role does not exist). The owner created it by hand with `sudo -u postgres createuser --createdb <user>`. Skills ticket sk-9ro.4 has an acceptance line waiting on this.

## Acceptance
- [ ] The Omarchy platform setup creates a Postgres role named after the login user with createdb, when Postgres is installed and the role is missing; a second run changes nothing
- [ ] It needs sudo: the task runs in the owner's terminal, never from an agent shell, and says so
- [ ] `task doctor` reports a missing role
- [ ] No user name written into a tracked file
