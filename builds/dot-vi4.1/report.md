# dot-vi4.1: The tickets/ format contract

Researched 2026-12-12 (local), read-only. Claim marks:

- **[V]** verified: run against the installed escript (`~/.local/bin/foreman`, built 2026-11-22) or measured from files.
- **[S]** read from source at `~/dev/utils/foreman` main `288293a`, not executed (write verbs were not run).
- **[I]** inferred.

Sources: `lib/foreman/ticket_file.ex` (codec), `ticket_store.ex` (load, save, graph), `ticket_cli.ex` (verbs), `ticket_status_machine.ex`, `ticket_files.ex` (board reader), `doc_cli.ex`, `doc_check.ex`, `doc_layout.ex`, `config.ex`, `config/schema.ex`, `adopt.ex`, `docs/specs/ticket-files.md`, `docs/specs/doc-layout.md`.

## 1. File format

### Location and naming

- `tickets/` at the git toplevel, flat, one file per ticket, named `<id>.md`. Closed tickets stay in place. [S][V]
- Only names ending `.md` are read; other entries are ignored. A `.md` entry that is a directory or symlink is an error, and so is `tickets/` itself being a symlink. [V]
- The `id` in frontmatter must equal the filename stem. [V]

### Ids

- Valid id regex: `\A[a-z][a-z0-9_]*-[a-z0-9]+(?:\.[1-9][0-9]*)*\z`. Uppercase is rejected. [V]
- **Top level:** `<prefix>-<code>`. The code is 4 random bytes mod 46656, base36 lowercase, left-padded to 3 characters, retried until not already in this checkout's `tickets/`. [S]
- **Prefix:** from the `foreman.toml` repo entry whose expanded `path` string equals the git toplevel exactly, and must match `\A[a-z][a-z0-9_]*\z`. `new` therefore fails in a worktree. [S]
- **Child:** `<parent>.<N>`, the lowest N from 1 that is free. A gap is refilled, so a deleted or renumbered child id is reused. Nesting is allowed (`a-b.1.2`). [S]
- **The id does not define the hierarchy.** Only the `parent` field does; nothing checks that a dotted id's stem equals its parent. [V]
- Existing ids are not all 3 characters: migrated codes run 1 to 4 characters and 275 of 556 top-level codes are digits only (`wow-194`, `we-12`). [V]

### Frontmatter fields

Unknown keys and duplicate keys are errors. One error is reported per file: the first failing rule in the order below. [V]

| Key | Type | Allowed | Default on `new` | Required |
| --- | --- | --- | --- | --- |
| `id` | string | id regex | generated | yes |
| `title` | string | non-blank | argument or `--title` | yes |
| `type` | string | `epic feature task bug decision chore` | `task` | yes |
| `status` | string | `open in_progress closed deferred parked` | `open` | yes |
| `priority` | integer | 0..4, 0 highest; `"2"` and `2.0` are rejected | `2` | yes |
| `parent` | id or null | must exist | null | yes |
| `blocked_by` | list of ids | each must exist | `[]` | yes |
| `related` | list of ids | may name absent tickets, or itself | `[]` | yes |
| `supersedes` | list of ids | may name absent tickets | `[]` | optional on read, always written |
| `discovered_from` | id or null | may name an absent ticket | null | yes |
| `labels` | list of non-blank strings | free text; `[a, 3]` is rejected | `[]` | yes |
| `created` | ISO date string | real calendar date | UTC today | yes |
| `closed` | ISO date or null | independent of `status` | null | yes |
| `close_reason` | non-blank string or null | independent of `status` | null | yes |
| `parked_reason` | non-blank string or null | required when `status: parked` | omitted | optional |
| `parked` | ISO date or null | required when `status: parked` | omitted | optional |
| `kind` | string or null | `break_fix mapping access feature internal` | omitted | optional |

There is no assignee field; `in_progress` is the claim.

### Reading

- The frontmatter is found with `\A---\r?\n(.*?)\r?\n---(?:\r?\n|\z)(.*)\z`. [S]
- It is parsed as general YAML. Block lists, `~`, an empty `parent:`, comments, folded scalars, quoted dates and CRLF line endings all load. [V]
- Leading blank lines of the body are dropped on read. [S]

### Canonical write form

Needed for byte-stable round trips. [S], and confirmed by reimplementing it against all 943 files [V].

```
---
id: dot-vi4.1
title: "JSON-quoted string"
type: decision
status: in_progress
priority: 2
parent: dot-vi4
blocked_by: ["a-1","a-2"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-13
closed: null
close_reason: null
---

<body>
```

- **Key order** is fixed: `id title type status priority parent blocked_by related supersedes discovered_from labels created closed close_reason parked_reason parked kind`. The last three are omitted when null.
- **`title`, `close_reason`, `parked_reason`** are JSON strings: escape `"`, `\` and control characters; non-ASCII is written raw.
- **The four lists** are compact JSON, sorted bytewise, with no space after commas. They are not de-duplicated on print. [V]
- **Everything else** is bare: ids, type, status, dates, integers, `null`.
- **Line endings** are LF; the file ends in exactly one newline.
- **Body:** one blank line after the closing `---`, then the body with trailing newlines trimmed to one. A blank body gives a file that ends at `---\n`.
- All 943 files end in a single newline and none contains a `---` line in its body. [V]

A file is rewritten only when its facts or body changed and the canonical print differs from the bytes on disk. Reads and no-op updates never normalise a file. The first real edit to a hand-written file rewrites the whole header. [S]

### Body conventions

The body is opaque Markdown. Section support is thinner than the conventions suggest:

- **`## Notes`** is the only heading the offline CLI knows.
- **`## Acceptance`** is read only by the board reader (`ticket_files.ex`). It counts `^\s*- \[([ xX])\]` under a heading spelled exactly `Acceptance`. [S]
- **`## Question`**, `## What to build`, `## Interfaces` and the rest are skill conventions that no code reads. [S]

How `note <id> "<text>"` appends: [S]

- The line is `- <UTC date> <actor>: <text>\n`. The actor is `--actor`, else `$FOREMAN_ACTOR`, else `user`.
- It finds the first line matching `^## Notes[ \t]*\r?$`. The section runs to the next `^## ` line or end of file.
- It trims the section's trailing newlines, adds `\n` and the line, and puts one blank line before any following section.
- With no Notes section it appends `\n\n## Notes\n` and the line, with no blank line under the heading.
- The text is inserted raw: embedded newlines become continuation lines, and nothing is escaped.

## 2. Verbs and semantics

### Common behaviour

- The root is `git rev-parse --show-toplevel`; outside a git checkout the verbs fail. [S]
- Every verb except `check` loads and validates all tickets first. One bad file makes `show`, `ls`, `ready` and `tree` exit 2. [V]
- `--json` prints compact JSON. Without it, ticket output is pretty JSON and errors print as `error: <text>`. [V]
- Exit codes: 0 success, 2 invalid input or validation failure. Lock-busy, I/O and filesystem errors exit 0 with `{"warning": ...}`. [S]
- Ticket JSON is the frontmatter keys plus `body`, with the four lists sorted and keys in alphabetical order. The optional keys appear only if present in the file. [V]

### `check`

Exit 2 if any error. Human output is one `file: reason` line per error; JSON is `{"valid":bool,"errors":[{file,reason,command?}],"warnings"?:[...]}`. [V]

1. **Per file**, in filename order: regular file, parses, the field rules above, id equals filename.
2. **Graph**, in id order: `missing parent: X`, `missing blocker: X`, `blocked_by cycle` (includes self-block), `parent cycle`, and `epic X cannot block its own child` (the blocker is an epic and an ancestor by the parent chain). [V]
3. **Document layout** for staged adds: see section 3.

Not checked, each confirmed by the scratch probe: [V]

- closed with no `closed` date or no `close_reason`
- an open ticket carrying a `closed` date
- an id with a foreign prefix
- duplicate list entries
- a dotted id whose stem differs from its parent
- dangling or self `related`

### `ls` and `ready`

- **`ls`**: all tickets, optional exact `--status` and `--type` filters, sorted by id bytewise. An unknown filter value returns `[]` with exit 0. [V]
- **`ready`**: `status == "open"`, `type != "epic"`, and every `blocked_by` ticket has `status == "closed"`. [V]
  - A deferred or parked blocker blocks forever. [V]
  - The parent's status and the parent's blockers are ignored. [S]
  - Sort: priority ascending, then `created`, then id bytewise. [V]
  - It accepts `--status` and `--type`; `ready --status closed` returns `[]`. [V]

### `tree`

- No argument: a list of the tickets with a null parent, each with recursive `children`.
- `tree <id>`: that ticket object with `children`.
- Built from `parent` only, sorted by id bytewise at each level. `blocked_by` plays no part. [V]

### Status

Statuses are `open`, `in_progress`, `closed`, `deferred`, `parked`. Every transition is allowed from any state. [S]

- Entering `closed` sets `closed` to UTC today, keeping an existing date. Leaving it nulls `closed` and `close_reason`.
- Entering `parked` sets `parked` to today; leaving it clears `parked` and `parked_reason`.
- **`close <id> --reason "<text>"`** requires a non-blank reason. Closing an already-closed ticket overwrites the reason and keeps the date.
- **`update --status closed`** closes with no reason; the reason rule lives only in the `close` verb.
- **`reopen <id>`** sets `open`.
- **`update --status parked --reason "..."`** is the only way to park. `new` does not accept `--reason`, so `new --status parked` fails validation. [S]

### Other write verbs [S]

- **`new`** takes a positional title or `--title`, and the flags `--type --kind --status --priority --parent --blocked-by --related --supersedes --discovered-from --labels --body`.
  - List flags are comma-separated, trimmed, de-duplicated and sorted.
  - `--parent ""` or `null` means none. The parent must exist but need not be an epic.
- **`update <id>`** takes the same flags. List flags replace the whole list; `--body` replaces the whole body.
- **`dep add|rm <id> <blocker>`** edits `blocked_by` only. There are no verbs for the other relations.
- **`related`, `supersedes`, `discovered_from`** are validated as id shapes and nothing else. They do not affect `ready`, `tree` or `check`. The board reader exposes them as edge types `related`, `supersedes`, `discovered-from`.

### `renumber <old> <new>` [S]

- Rewrites the ticket's id and file, and every `parent`, `discovered_from`, `blocked_by`, `related` and `supersedes` reference.
- Rewrites whole-token mentions in every ticket body. A lookahead leaves `old.3` alone.
- It does not rename children: `old.1` keeps its id and gets `parent: new`.
- It does not touch `builds/<old>/` or other repos.

### Write protocol [S]

- Lock: `mkdir <git-dir>/.foreman-write-lock`, which is per worktree. A leftover lock blocks all reads and writes until removed by hand.
- Before writing, the whole directory is re-read and compared with what was loaded; any difference aborts with "tickets changed since read".
- Changed files are written to `prepared/` in the lock directory. Originals are renamed into `originals/` and compared. New files are published with a hard link, which never replaces an existing file.
- The whole post-edit set is validated (fields and graph) before anything is published.

## 3. `doc path`, `foreman.toml` and hooks

### `foreman.toml`

Lives at `~/.config/foreman/foreman.toml`, overridable with `FOREMAN_CONFIG_DIR`. An optional `foreman.local.toml` overlay merges repos by `key`; it does not exist on this machine. [V]

- **Schema keys per `[[repos]]`:** `key`, `path` (both required), `prefix`, `tickets` (must be `"files"`), `code_path`, `default_kind`, `github`, `forge`, `merge_policy`, `merge_base`, `color`, `enabled`, `try_it.paths`, `docs.allow`, `docs.legacy`. [S]
- **Keys in use today:** `key`, `prefix`, `path`, `github`, `tickets`, and one `docs = { allow = [".agents/skills/**"] }` on form-engine. [V]
- **Offline readers use only** `path`, `prefix`, `code_path` and `docs`. But the loader validates the whole file, including board sections merged from built-in defaults. [S]
- `key` and `path` uniqueness is enforced at load. Prefix uniqueness is not; a duplicate surfaces only as a `doc path` error. [S]
- Paths starting `~/` are expanded. Six entries use `~/`, one is absolute. [V]

### `doc path`

Prints an absolute path and creates nothing. Errors go to stderr with exit 2; `--json` gives `{"path":...}`. [V]

- **`doc path <kind> <ticket-id> [--next]`** gives `<repo path>/builds/<id>/<name>`.
  - The repo is chosen by the id's prefix, from any directory. [V]
  - The ticket need not exist. [V]
  - Kinds: `brief message report review loop pr plan evidence`.
  - Names: `brief.md`, `report.md`, `review.md`, then `-r<N>` from round 2; `message-r<N>.md` always; `loop.md`, `pr.md`, `plan.md`; `evidence` is a directory.
  - `--next` is the highest existing round plus 1, not the first gap. [S]
- **`doc path note <kind> <slug>`** gives `<repo>/notes/<local date>-<kind>-<slug>.md`.
  - The repo is found from the working directory by git common dir, so worktrees resolve to the main checkout. [S]
  - Kinds: `research diagnostic audit update message check decision retro`.
  - Slug: lowercase kebab-case, at most 40 characters.

### Layout check inside `check`

- Judges only `.md` and `.html` files staged as adds: `git diff --cached --name-only -z --no-renames --diff-filter=A`. [S]
- Allowed everywhere: `README.md`, `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, and `docs.allow` globs (`*`, `**`, `?`).
- Allowed paths:
  - `docs/<name>.md`
  - `docs/specs/<slug>.md`, `<slug>.design.md`, `<slug>/…`
  - `docs/adr/NNNN-<slug>.md`
  - `docs/machines/<name>.md`
  - `handoffs/<name>.md`
  - `tickets/<name>.md`
  - `notes/<date>-<kind>-<slug>.md`
  - `builds/<valid-id>/<fixed name>` and `builds/<id>/evidence/…`
- New files under a `docs.legacy` folder are refused. Each error carries a suggested `foreman doc path …` command.
- If git cannot be read, the layout check is skipped with a warning.

### Hooks

Every hook calls the literal command `foreman check` from the repo root and relies on a non-zero exit. A replacement must keep that name and exit behaviour, or every hook must be edited. [V]

- **Six repos** have `core.hooksPath=.foreman/hooks` and a `pre-commit` containing the marked block `# BEGIN FOREMAN CHECK` / `foreman check || exit $?` / `# END FOREMAN CHECK`. Those are form-engine, foreman, skills, we_go_next_dev, wow-addons and ui-o-matic.
- The foreman repo appends `mix format`, `mix compile` and `mix foreman.hygiene` after the block.
- Five of the six also carry one-line shebang stubs for `post-checkout`, `post-merge`, `pre-push` and `prepare-commit-msg`.
- **dotfiles** leaves `core.hooksPath` unset and runs `foreman check` as a lefthook pre-commit job (`lefthook.yml`).
- `foreman adopt` is what writes the block, sets `core.hooksPath`, moves an existing hook to `pre-commit.user` behind a wrapper, and adds the `<!-- BEGIN FOREMAN -->` block to AGENTS.md. [S]

## 4. Measured use (2026-12-12, seven registered repos)

All 943 files parse, match their filenames, use LF, and carry no unknown keys. Every dotted id's stem equals its parent. No reference of any kind is dangling or cross-prefix. [V]

### Counts and shape

| Repo (prefix) | Tickets | Open | In progress | Closed | Deferred | Ready | Epics | Max children | `blocked_by` edges | Longest chain | Largest file |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| form-engine (fe) | 51 | 20 | 2 | 29 | 0 | 6 | 5 | 24 | 39 | 6 | 2.4 KB |
| foreman (fm) | 216 | 68 | 6 | 142 | 0 | 48 | 16 | 33 | 101 | 6 | 18 KB |
| skills (sk) | 54 | 16 | 1 | 37 | 0 | 13 | 3 | 14 | 18 | 3 | 3.8 KB |
| dotfiles (dot) | 73 | 24 | 5 | 44 | 0 | 15 | 4 | 31 | 55 | 7 | 7.1 KB |
| we_go_next_dev (we) | 118 | 20 | 4 | 92 | 2 | 11 | 13 | 15 | 65 | 4 | 6.2 KB |
| wow-addons (wa) | 12 | 3 | 1 | 8 | 0 | 0 | 2 | 5 | 5 | 3 | 2.5 KB |
| ui-o-matic (wow) | 419 | 205 | 9 | 205 | 0 | 185 | 16 | 31 | 91 | 7 | 80 KB |
| **Total** | **943** | **356** | **28** | **557** | **2** | **278** | **59** | **33** | **374** | **7** | |

- **Size:** 1.88 MB in total. The median file is about 1.2 to 1.6 KB in every repo; p95 is at most 6.4 KB. 13 files exceed 10 KB.
- **Largest files:** `wow-194` (80 KB, 1,104 lines, 897 of them Notes lines), `wow-101` (31 KB), `fm-c2w` (18 KB).
- **Largest parents by direct children:** `fm-c2w` 33, `wow-140` 31 (35 descendants), `dot-ttt` 31, `fm-9mm` 24, `fe-lwp` 24, `fm-zgd` 18 (24 descendants).
- **Parent depth:** at most 2 levels below a root (fm 6 tickets, wow 23).
- **Fan-in and fan-out:** at most 7 blockers on one ticket (we) and at most 8 dependents of one ticket (fm). 250 tickets have blockers; 191 of those have exactly one.
- **Speed today:** `foreman check` on 73 tickets takes 0.3 s, mostly runtime start-up.

### Field use

| Field or value | Use |
| --- | --- |
| `type` | task 415, feature 302, bug 96, decision 65, epic 59, chore 6 |
| `priority` | P0 8, P1 140, P2 574, P3 217, P4 4 |
| `status` | `parked` never used; `deferred` on 2 tickets (we) |
| `parent` | 531 tickets |
| `blocked_by` | 250 tickets |
| `labels` | 438 tickets, 321 of them in wow |
| `related` | 131 tickets, 208 references; 125 tickets and 201 references are in wow |
| `discovered_from` | 10 tickets |
| `supersedes` | 1 ticket |
| `kind` | 8 tickets, all `internal`, all in fm |
| `parked`, `parked_reason` | never |

- **Labels:** wow has 58 distinct labels and up to 6 on one ticket. Elsewhere labels are few and mostly `wayfinder:*`. fe and wa use none.
- **Non-epic parents:** 68 children hang off a feature or task (wow 62, fm 6).
- **Dotless ids with a parent:** 144 (wow 106, we 38), from the Linear and beads migrations. One parent in wow has a gap in its child numbers.
- **Closed with no `close_reason`:** 188 (wow 168, we 20). No ticket breaks the date pairing: closed always has a date, non-closed never does.
- **Titles:** up to 164 characters; 89 contain non-ASCII and 5 contain a quote or backslash. `close_reason` runs to 844 characters, never multi-line.

### Body use

- **Notes:** 529 tickets have a `## Notes` section. Inside them, 695 lines have the `- <date> <actor>: ` shape, 71 are other bullets and 4,111 are continuation lines. Migrated comments are multi-line.
- **Actors seen:** `user`, `claude`, `ryan messner`, `Ryan Messner`, `research`, `mayor`.
- **Awkward Notes:** 11 tickets have two `## Notes` headings, and 11 have Notes somewhere other than last.
- **Acceptance:** 299 tickets have an exact `## Acceptance` heading, with 818 checkboxes. The 77 in wow have none. At least 62 more tickets use `Acceptance criteria`, `Acceptance Criteria` or `Acceptance checks`, which the board reader does not count.
- **Question:** 79 tickets have `## Question` (dot 50, fm 15, we 14).
- **Other:** 7 bodies are empty; 15 files contain fenced code.

### Canonical form

846 of 943 files are byte-identical to `print(parse(file))`. Of the other 97:

- 95 lack the `supersedes` line (fm 41, fe 30, sk 24).
- 2 in dotfiles are hand edits; the one I identified, `dot-7zo.6`, has spaces after the commas in `blocked_by`.

## 5. Quirks and bugs to decide on

1. **Spec and code disagree on the hold status.** `docs/specs/ticket-files.md` describes `on_hold`, `on_hold_reason`, `on_hold_since` and `new --status on_hold --reason`. The code on main and the installed escript use `parked`, `parked_reason`, `parked`, and reject `on_hold` as "invalid status". [V] The field is unused in all 943 tickets, so renaming or dropping it costs nothing.
2. **Bytewise id sort.** `ls`, `tree` and the `ready` tiebreak put `.10` before `.2`. [V] A natural sort already exists in `Foreman.TicketId` but the CLI does not use it.
3. **Two clocks.** Ticket dates (`created`, `closed`, notes) are UTC; `doc path note` uses the local date. At 19:35 EST tonight tickets were dated 2026-12-13 and note paths 2026-12-12. [V]
4. **One bad file stops every verb except `check`.** [V] The board reader instead keeps going per file.
5. **Exit 0 on lock-busy and I/O errors.** A script cannot tell a skipped write from a successful one without re-reading. A crashed writer leaves a lock that must be removed by hand. [S]
6. **`ready` ignores the parent.** 5 ready tickets in wow have a closed parent. A blocked epic does not block its children. A deferred or parked blocker blocks forever. [V]
7. **Epics never close themselves.** 5 open or in-progress epics have every child closed. [V]
8. **Close reason is enforced only by the `close` verb.** `update --status closed` and hand edits skip it, and `check` accepts closed tickets with no date or reason. 188 real tickets have no reason. [V]
9. **Ids and hierarchy are independent.** `update --parent` can move a dotted child. `renumber` leaves children's ids alone. 144 real tickets are parented with dotless ids. A rewrite must not derive the parent from the id.
10. **Child numbers are reused.** `new --parent` fills the lowest gap. [S]
11. **Ids are allocated per checkout.** Two branches can mint the same child id; the intended remedy is a git add/add conflict followed by `renumber`. The 3-character code space is 46,656.
12. **No prefix check.** A ticket with another repo's prefix passes `check`. [V] `doc path` would then route its documents to the other repo.
13. **Reads are lenient, writes are strict.** Any YAML loads, but comments, block style and quoting are lost on the first write. Duplicate list entries survive `print`, though `dep add` and the list flags de-duplicate. [V][S]
14. **Fragile title quoting.** An unquoted title containing `: ` fails to parse [V], and an unquoted title containing ` #` is silently truncated. [I] Canonical JSON quoting avoids both; a strict reader could require it.
15. **`## Notes` handling is naive.** `note` uses the first `## Notes` line, even inside a code fence, and inserts text raw. 11 tickets already have two Notes sections.
16. **`check` depends on git state.** The layout half reads the index and `foreman.toml`, so the result differs between a hook run and a manual run. The ticket half needs neither.
17. **Config coupling.** `new`, `doc path` and the layout check load the full board config. A replacement needs only `repos[].{key,path,prefix,code_path,docs}` and must tolerate the other keys.
18. **`new` works only in the main checkout** (exact path match). Every other verb operates on whatever checkout it is run in, including a worktree's own copy of `tickets/`.
19. **Small inconsistencies:**
    - Unknown `--status` or `--type` filter values return `[]` silently.
    - `ready` accepts a `--status` filter that can only empty the result.
    - `--kind` values are specific to another project (`break_fix`, `mapping`, `access`).
    - `--next` picks max plus 1, while child ids pick the first gap.
    - Human-mode errors go to stdout.
    - The directory-entry error message dumps a raw Elixir struct.

### Side findings, outside the contract

- `~/dev/dotfiles/lefthook.yml` has no `pre-push:` key. The `ci` job (`task ci:run`) sits under `commit-msg`, so it runs on every commit rather than on push. [V]
- `~/dev/dotfiles/AGENTS.md` still describes beads hooks and "Beads (house mode)", though the repo was migrated to ticket files in commit `8ea123c`. [V]
- The earlier report `builds/dot-7zo.3/report.md` says `foreman.toml` holds `merge_policy`; no entry sets it today. [V]

### Not verified

- No write verb was run. `new`, `update`, `close`, `reopen`, `dep`, `note`, `renumber` and the lock protocol are from source only.
- The byte-stability claim rests on my Python reimplementation of `print` matching 846 files; it was not checked by running the Elixir printer.
- `foreman adopt` and the beads conversion were read only as far as the hook and AGENTS.md blocks.

The measurement script is at `/tmp/claude-1000/s/164484195366/scratchpad/stats.py` and the probe repo at `/tmp/claude-1000/s/164484195366/scratchpad/probe`. Both are in the session scratchpad and will not survive cleanup.
