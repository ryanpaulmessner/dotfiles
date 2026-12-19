# AGENTS.md — ~/dev

Root default shared across all repos. Each repo has its own `AGENTS.md`/`CLAUDE.md` with specifics — **read the local file first.** Keep repo-specific state out of this file; it encodes scars and routing, not an inventory. This file is canonical; `CLAUDE.md`/`GEMINI.md`/`.cursorrules` are symlinks to it — **edit `AGENTS.md`, never the symlinks.**

## Working agreement (read this before writing code)

These are the recurring mistakes. Avoid them.

1. **Don't break what works.** Already-working behavior is a contract. If something worked before the last change, inspect or revert *that change* first — don't debug forward. A regression is worse than a missing feature.
2. **Don't over-abstract.** Keep divergent cases as separate functions until a shared pattern is actually proven. A "universal" function for things with individual behaviors causes bugs.
3. **Wrong behavior ≠ an error.** If the user describes something behaving wrong (not throwing), reason about the behavior — don't go grep logs/errors hunting for a stack trace that isn't there.
4. **Don't over-read scope.** Paired tasks aren't one task; a word in the prompt isn't a literal spec. On ambiguous scope, ask — don't build the maximal interpretation.
5. When making technical decisions, do not give much weight to development time. Instead prefer quality, simplicity, robustness, scalability, and long term maintainability 6. **No aimless cleanup.** No "while I'm here" refactors or tidying. Frame every change against a concrete objective.
6. When doing bug fixes absent a stack trace or some other direct evidence of where the code is going wrong, always start with reproducing the bug in an E2E setting as closely aligned with how an end user might experience them.
This makes sure you find the real problem so your fix can actually solve it.
7. **Port logic, leave cruft.** When adapting older code, bring the working logic; leave dead/vestigial parts behind.
8. **Follow the repo's stated standards.** Read the local AGENTS.md first (e.g. data-driven design in the addons). Don't drift to OO/your defaults.
9. **Probe, don't guess, against unknown APIs.** In WoW or other games where the live environment is outside our direct control: write a probe, read the answer back from SavedVariables, then act.  In languages that have it, use a repl. In compiled languages, write print/trace statements to ensure api surface unless we have a trusted documentation source on a compatible version. 
10. **Keep the active plan visible.** For multi-step work, hold a short checklist and update it as scope changes. Don't silently drop remaining items, mark a Linear ticket Done with known gaps, or move to the next module just because the current mechanism works.
11. When end-to-end testing a product, be picky about the UI you see and be obsessed with pixel perfection.  If something clearly looks off, even if it is not directly related to what you are doing, try to get it fixed along the way.

## Design preferences

- **Complex state → state machine skeleton.** When a feature has nontrivial state mechanics (modes, lifecycles, multi-step flows, retries, input handling), design it as an explicit state machine first: states, events, transitions, guards and effects declared as data/a table, with behaviour hung off that skeleton. Goal: the behaviour reads declaratively for humans and LLMs alike. Own small table + pure `step` returning effects as data in every stack (Elixir: macro + `:gen_statem` only when timeouts are needed; Lua: shared `Fsm.lua`; C/Zig: dense const table; Rust: a `macro_rules!` crate that generates the enums, an exhaustive `step` and a const table, as docket's `docket-fsm`); build each stack's helper lazily, in the first buildout that needs it. Full rule: `principles` skill → `state-machine-skeleton`.
- **Herdr runs, docket records.** Herdr owns what is live: terminals, sessions, spaces, keys, which agent is working now. Docket owns the record: tickets, dependencies, questions, documents and views of them, in git. To place something new: needed tomorrow with nothing running → docket; about a live process or the screen → Herdr; connects the two (launch a build for a ticket, tell a terminal its question was answered) → glue in the skills, in neither tool. Docket may read Herdr (`ticket=<id>` labels) and must work without it; Herdr stores no ticket state.

## Workflow

- **Plan → tickets → rundown → pushback.** For non-trivial work, plan into the repo's tickets first (its detected tracker), then give a short rundown of your understanding so I can push back *before* you execute. Keep tickets in sync; close them only after verification.
- **Put it in my hands before asking.** Slice work so something I can run lands early. When a change is something I can use (a command, a window, a key, a page), make it runnable on my machine, tell me exactly what to try and what I should see, and ask for my approval in terms of what I tried; a bare yes/no card is not assent. Where trying is not feasible (ticket-only changes, refactors, CI), say so and ask plainly.
- **Verify empirically, not by assertion.** WoW: deploy → `/reload` → screenshot/SavedVariables. Elixir: tests. Don't claim it works without evidence.
- **Frequent PRs, protected main.** Granular commits per phase on a feature branch; a coordinator pushes the branch and opens a PR without being asked, so the history is visible. Never push main/master. Merge only after I select Approve for the current head on docket's Pull requests screen. Exception: where the project sets `records_merge = true`, a PR changing only `tickets/` into the work branch may merge without Approve once `docket pull show URL --json` returns `reason: records_only`; docket decides which PRs qualify. Never ask for merge approval. Get the SHA with `gh pr view <number> --repo <owner/name> --json headRefOid`, then run `gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>` alone. Never use `--auto`. The guard checks only `docket pull show URL --json` for owner approval at the pinned head. A changed head needs fresh approval unless that query returns `reason: approval_carried` for the pinned head after only clean merges of the base branch. Build sessions never push. Write every PR body with the `pr` skill (load it before `gh pr create` or `gh pr edit --body`); no freehand bodies, including for small PRs. Mark agentic PR comments as agentic. Avoid PR noise from autoformatting.
- **Tickets.** Use `docket` in dotfiles, skills, docket and form-engine. A repo still on foreman tickets: its first work is migrating it to docket, before anything else. The `tickets` skill has the commands for both. Same verbs: `ready`, `show`, `new`, `update`, `note`, `close --reason`, `dep`, `check`, `doc path`. Run `check` with the repo's tracker after edits. Never `bd`. Create tickets in the main checkout; build sessions report new work and the coordinator files it. Repos without `tickets/` are untracked; onboarding requires user approval in the main checkout.
- **READMEs at epic close.** Not per ticket: when an epic closes, update the repo's README for what a reader now needs to know (or say in the close reason that nothing changed for a reader). A repo without a README gets one then.
- **Capture gotchas immediately.** A rediscovered API/workflow fact goes back into the relevant doc/AGENTS.md before moving on. Keep docs terse (brevity filter: medium).

## Make these integral

- **`utils/skills`** — my house skill set (one rationalized set from mattpocock, superpowers, pstack + my own; `catalog.toml` is the manifest). Prefer an existing skill over ad-hoc work: start with `flow` (the map), then `tight-spec` → `to-tickets` → `implement` (`tdd`, `verify-before-claiming`, `code-review`), `diagnosing-bugs`, `codebase-design`, `principles`, `handoff`, `grilling`. Build sessions run as Herdr terminals through `dispatch`: coordinators launch pi builds in isolated worktrees, and builds send questions and report paths back with `hc send`. Follow its local `AGENTS.md` before editing it.
- **Spec / Verifier / Environment split** — use `/tight-spec` when scope can drift before building, and
  `/verify-before-claiming` before reporting implementation done. Expensive deterministic NEVERs are enforced
  by Claude Code and pi using `~/.claude/hooks/`; prose rules here are memory, not enforcement.

## Environment (Omarchy and macOS)

- `rm` is aliased to `trash` and **fails in the agent shell — use `/usr/bin/rm`** for throwaway deletes.
- Claude Code plugins are installed only by the owner with no sessions open; never answer another session's dialog.
- `fd`, `rg`, `bat`, `lazygit` are available.
- Check the WoW workspace instructions for the local client path.
- Secrets live in `~/.ssh/` — never put a secret file's path or value in any tracked file.
- `~/.zshrc`, `~/.gitconfig`, `~/.aliases` and `~/.config/<tool>` are symlinks into `~/dev/dotfiles` (pushed to GitHub). Secrets, key paths and machine-specific lines go in the untracked `~/.zshrc.local`, `~/.gitconfig.local` or `~/.aliases.local`.
- Claude Code (`task claude:hooks` in dotfiles) and pi (house-guard) check Bash for bare `rm`, destructive Git commands,
  pushes without a matching named feature branch refspec, and commits with obvious secrets or local paths in the diff.
  Claude Code (`block-file-write.py` on Edit, Write and NotebookEdit), pi (house-guard) and agy builds started by
  dispatch (`agy-hook.py`) check edit and write tools for docket owner records; an agy session started any other way
  is unguarded. If a hook blocks something legitimate, ask rather than bypassing it casually.

## Suites (read the local doc for details)

- **`music/`** — Elixir live-coding suite; read each app's local `CLAUDE.md`. Durable boundaries: jazz/theory lives in `harmony`, scheduling in `Waveform.PatternScheduler`, parsing in `UzuPattern` — use them, don't rebuild. Unit-only tests often use `mix test --exclude integration` (the rest need SuperCollider).
- **`games/wow-addons/`** — WoW addon workspace; the parent `AGENTS.md` is mandatory. Each addon may be its own repo (workspace root is not git). Deploy loop: `luajit -bl <file>` syntax-check → `cp` to client AddOns → user `/reload`s → read SavedVariables. Never deploy during raid/combat.
  - **`ui-o-matic`** — active monolith effort ("port the knowledge, rewrite the code"). Its local `PARITY.md` is the source of truth for feature coverage — don't rely on memory. Issue tracking: foreman ticket files (`tickets/`, ids `wow-###`) since 2026-11-21; under the migrate-first rule, any new work there starts by moving them to docket. Linear team WOW is a frozen archive.
  - **`we_go_next_dev`** — Phoenix combat-log BI/diagnostic tool. Read its `CLAUDE.md` for the medallion/layer boundaries.
- **`games/gw2`** — Phoenix app (GW2 progress & economy). `mix precommit` is the done gate; `Req` for HTTP.

## Elixir house rules (all mix repos)

Use local Mix aliases first. Default checks: `mix test` (`--failed`, `path:line`; `--exclude integration` where needed), `mix format`, and `mix precommit` when present. Zero compile warnings. Never `String.to_atom` on user input. No `Process.sleep` in tests — use `start_supervised!` plus monitors/synchronous calls. Don't add a dep a transitive one already provides. Parallel worktrees need their own test database (name it per checkout) and a hermetic suite that passes on a fresh database: a shared `*_test` DB lets one branch's migrations break another's run.
