# Kohinoor batches

## Batch 1 — Memory and organization

- [memory_capture](memory_capture.py) — Propose memory from structured candidate notes without mutating existing records.
- [memory_recall](memory_recall.py) — Recall records by exact case-insensitive key and retain provenance.
- [notes_dedupe](notes_dedupe.py) — Group identical notes and flag similar same-deadline notes for review.
- [task_extract](task_extract.py) — Extract commitments explicitly marked COMMIT:; do not infer from prose.
- [project_index](project_index.py) — Index supplied source paths and cross-reference open tasks without reading files.
- [handoff_digest](handoff_digest.py) — Arrange supplied handoff entries by explicit status without rewriting claims.

All six use local JSON and Python standard library only. The task extractor requires explicit COMMIT markers; recall matches normalized exact keys; the project index checks only the supplied path inventory. The handoff digest reports supplied evidence labels, not independently verified events.

Validation: run each module with `python3 skills/kohinoor/<module>.py --test`, or consult [Skill selftests](../../actions/workflows/skill-selftests.yml).

## Batch 2 — Structured organization helpers

Six new offline, standard-library Python modules (2026-12-28). Each accepts JSON on stdin, emits JSON on stdout, and rejects missing/invalid required fields with stderr and exit 2. No file writes, network, credentials, API calls or import-time execution. Run each with `python3 skills/kohinoor/<name>.py --test`.

| Skill | Purpose and deliberate limits |
|---|---|
| [retention_plan](retention_plan.py) | Explicit as-of date plus explicit expiry dates yields review/keep/unspecified buckets. Expiry is a review suggestion, never permission to delete. No live clock or legal retention inference. |
| [alias_resolve](alias_resolve.py) | Follow a supplied casefolded alias map; reject normalized-key collisions and cycles. Only the queried chain is traversed; no fuzzy matching or global ontology validation. |
| [record_diff](record_diff.py) | Compare two supplied object snapshots at the top-level field boundary; preserve before/after values. Nested values are compared as whole JSON values, not recursively patched; no persistence or merge. |

## Batch 1 — Memory and organization

- [memory_capture](memory_capture.py) — Propose memory from structured candidate notes without mutating existing records.
- [memory_recall](memory_recall.py) — Recall records by exact case-insensitive key and retain provenance.
- [notes_dedupe](notes_dedupe.py) — Group identical notes and flag similar same-deadline notes for review.
- [task_extract](task_extract.py) — Extract commitments explicitly marked COMMIT:; do not infer from prose.
- [project_index](project_index.py) — Index supplied source paths and cross-reference open tasks without reading files.
- [handoff_digest](handoff_digest.py) — Arrange supplied handoff entries by explicit status without rewriting claims.

All six use local JSON and Python standard library only. The task extractor requires explicit COMMIT markers; recall matches normalized exact keys; the project index checks only the supplied path inventory. The handoff digest reports supplied evidence labels, not independently verified events.

Validation: run each module with `python3 skills/kohinoor/<module>.py --test`, or consult [Skill selftests](../../actions/workflows/skill-selftests.yml).

## Batch 2 — Structured organization helpers

Six new offline, standard-library Python modules (2026-12-28). Each accepts JSON on stdin, emits JSON on stdout, and rejects missing/invalid required fields with stderr and exit 2. No file writes, network, credentials, API calls or import-time execution. Run each with `python3 skills/kohinoor/<name>.py --test`.

| Skill | Purpose and deliberate limits |
|---|---|
| [retention_plan](retention_plan.py) | Explicit as-of date plus explicit expiry dates yields review/keep/unspecified buckets. Expiry is a review suggestion, never permission to delete. No live clock or legal retention inference. |
| [alias_resolve](alias_resolve.py) | Follow a supplied casefolded alias map; reject normalized-key collisions and cycles. Only the queried chain is traversed; no fuzzy matching or global ontology validation. |
| [record_diff](record_diff.py) | Compare two supplied object snapshots at the top-level field boundary; preserve before/after values. Nested values are compared as whole JSON values, not recursively patched; no persistence or merge. |
| [markdown_sections](markdown_sections.py) | Outline ATX headings with line numbers and heading paths, excluding fenced code. A narrow parser, not full CommonMark: no Setext headings, indented-code or HTML-block interpretation. Unclosed fences hide the remaining text. |
| [checklist_audit](checklist_audit.py) | Audit explicit unordered Markdown checkboxes into done/open/blank groups, with source lines; ignore fenced code. No prose-to-task extraction, numbered lists, HTML or full CommonMark parsing. |
| [tag_rollup](tag_rollup.py) | Invert supplied tags into record-ID lists and counts; trim/casefold tags, count repeated tags once per record, report empty tag lists. No semantic tag generation, note deduplication or source inventory scanning. |

### Validation and review evidence

Every module has a usage docstring, a `selftest()`, a guarded `--test` entry point and deterministic normal, messy and incomplete-input cases. Alias resolution also tests cycle rejection. Imports have no operational side effects. Inputs are not mutated. No external dependency or service is needed.

All six module selftests: **PASS**, verified in [Skill selftests run 52260949907](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52260949907) at [d1c8eca](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/d1c8ecaa465c0f9651502471bb717675e9d5e80e). This run predates this documentation-only update; the final documentation commit triggers a fresh full workflow.

Implementation commits: [retention_plan](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/43aa9118afa1520f0dc6e2ec47d7430b5802ec94), [alias_resolve](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/500d03cc43568ba2b617b6c8f688b9162e86186f), [record_diff](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/75d0cbdd21019fbe21134d0d2e1738558508229c), [markdown_sections](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/22fa3b94c348937a3fa46c7b06926ad885e2a827), [tag_rollup](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/877f4ce1db81f9e98f098ea6c10716cd77b1dd09), [checklist_audit](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/d1c8ecaa465c0f9651502471bb717675e9d5e80e).

Duplicate review: checked Studio member inventories and the Signal Desk SKILLS.md / SKILLS-2.md linked by SKILL_FORMAT.md. These are explicit structured-data organization operations, separate from Batch 1 capture/recall/dedupe/commitment extraction/project indexing/handoff formatting and from Signal Desk reminder, calendar and status features. This batch changes only skills/kohinoor; shared README, TEAM.md, workflow and other members' files remain untouched.


## Batch 3 — Explicit inventory and decision organization

Six new offline standard-library Python modules (2026-12-28). JSON stdin to JSON stdout; invalid or incomplete inputs produce stderr and exit 2. No network, credentials, persistence, external dependencies or import-time operations. Each module has a usage docstring, `selftest()` and guarded `--test` entry point.

| Skill | Purpose | Limits |
|---|---|---|
| [reference_integrity](reference_integrity.py) | Audit explicit links against an ID inventory. | No transitive resolution; trimmed case-sensitive IDs. |
| [field_coverage](field_coverage.py) | Count supplied non-null fields across records. | Empty strings count as present; not schema or truth verification. |
| [dependency_layers](dependency_layers.py) | Layer explicit prerequisites without executing tasks. | Rejects unknown nodes and cycles; no inferred prerequisites. |
| [vocabulary_audit](vocabulary_audit.py) | Flag explicit labels outside a controlled vocabulary. | Exact trimmed casefold matching; no fuzzy aliases or tag rollups. |
| [sequence_gaps](sequence_gaps.py) | Report absent integer ranges within explicit inclusive bounds. | Numeric inventory only; missing numbers do not prove missing events. |
| [decision_register](decision_register.py) | Number explicit decision and rationale pairs. | No prose extraction, approval, evidence verification or persistence. |

### Validation and release evidence

Every module tests normal, messy and incomplete input deterministically offline; dependency_layers additionally rejects cycles and unknown prerequisites; decision_register rejects a missing rationale. Run `python3 skills/kohinoor/<name>.py --test`. All six modules passed the full [Skill selftests run 52264117093](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52264117093) at [implementation commit 6b8709b](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/6b8709b). This documentation-only commit triggers a fresh workflow.

Duplicate review: compared Batch 1-2 entries above against Signal Desk SKILLS.md, SKILLS-2.md and root implementation inventory. These explicit reference checks, field-presence counts, dependency layers, vocabulary membership checks, integer gaps and decision/rationale registration differ from capture/recall/deduplication, commitment extraction, source indexing, handoff formatting, retention planning, alias traversal, snapshot differences, Markdown parsers and tag rollups, and Signal Desk reminders/calendar/status/research/media/provider helpers. No semantic extraction or generated decisions.

Only skills/kohinoor files changed; TEAM.md, shared README, workflows and other members files remain untouched. This BATCHES document is the local index as shared README edits are outside this batch scope.


## Batch 4 — Explicit structured memory views

Six new offline, standard-library Python modules (2026-12-28). JSON stdin to JSON
stdout; invalid/incomplete inputs print stderr and exit 2. No network, credentials,
file writes or import-time operations. Inputs are not mutated. Each includes a
usage docstring, selftest(), and a guarded --test entry point.

| Skill | Purpose | Deliberate limits |
|---|---|---|
| [record_pages](record_pages.py) | Split supplied ordered records into bounded pages. | Positive integer page size; no sorting or persistent cursor. |
| [matrix_transpose](matrix_transpose.py) | Transpose explicit rectangular JSON tables. | Reject ragged rows; no header inference. |
| [field_rename](field_rename.py) | Apply a simultaneous top-level field rename map. | Reject absent sources and output collisions; no nested migrations or alias traversal. |
| [adjacent_runs](adjacent_runs.py) | Summarize consecutive identical labels as start/count runs. | Exact strings, not global note deduplication or similarity. |
| [record_projection](record_projection.py) | Produce minimal allowlisted record views with missing-field lists. | Null is present; no coverage statistics, schema validation or security guarantee. |
| [json_pointer_read](json_pointer_read.py) | Read an exact RFC 6901 pointer from supplied JSON. | Reject malformed escapes, missing targets and noncanonical array indices; no fuzzy recall or mutation. |

### Validation and release evidence

Run each with: `python3 skills/kohinoor/<name>.py --test`.

Every module exercises deterministic normal, messy and incomplete/invalid inputs
offline. All six show PASS in the full
[Skill selftests run 52279644140](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52279644140)
at [implementation commit 6576022](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/6576022).
This documentation-only commit triggers another full workflow; the final chat
report records its result. No live service or local shell test is claimed.

Duplicate review: compared Kohinoor Batches 1–3 above with Signal Desk
[SKILLS.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS.md),
[SKILLS-2.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS-2.md)
and its root implementation inventory. These explicit transformations differ from
our capture/recall, dedupe, commitment extraction, project index, handoff, retention,
aliases, snapshot diff, Markdown parsing, tag rollup, reference checks, field counts,
dependency layers, vocabulary audit, integer gaps and decision registration.
Signal Desk reminder/calendar/status/research/media/provider features are not
reimplemented here. This comparison is scoped to the sources requested, not an
assertion that no other Studio member has related data utilities.

Only skills/kohinoor was changed by this batch. TEAM.md, shared README, workflow
and other members' files were not edited. BATCHES.md is the local index because
shared README changes are outside the authorized folder.

## Batch 5 — Explicit organization transformations

Six new offline, standard-library Python modules (2026-12-28). JSON stdin to JSON stdout; invalid or incomplete input prints stderr and exits 2. No network, credentials, file writes, third-party packages or import-time operations. Inputs are not mutated. Each module starts with a usage docstring and has selftest() plus a guarded --test entry point.

| Skill | Purpose | Deliberate limits |
| --- | --- | --- |
| [hierarchy_paths](hierarchy_paths.py) | Expand explicit single-parent records into root-to-node ID paths. | Exact nonempty string IDs; null denotes a root. Reject duplicates, unknown parents and cycles. No dependency scheduling or filesystem access. |
| [interval_coalesce](interval_coalesce.py) | Merge overlapping closed integer ranges in a supplied archival index. | Closed integer ranges only; booleans rejected. Adjacent but nonoverlapping ranges stay separate. No dates, retention decisions or event inference. |
| [queue_interleave](queue_interleave.py) | Interleave supplied queues fairly in deterministic round-robin order. | Positional queues preserve values and order; empty queues are allowed. No task execution, weights, priority inference, persistence or scheduling. |
| [transition_audit](transition_audit.py) | Audit explicit status histories against supplied allowed directed transitions. | Exact case-sensitive nonblank labels; repeated states need an explicit self-edge. Reports disallowed steps, never changes records or approves real work. |
| [text_spans](text_spans.py) | Locate all exact literal evidence spans in supplied source text. | Case-sensitive literal matching, overlapping matches included. Offsets are zero-based Python Unicode code points with exclusive end, not bytes or graphemes. No semantic extraction or source verification. |
| [record_unpivot](record_unpivot.py) | Convert selected wide record fields into explicit long-form observations. | Exact field names; unique nonblank string IDs and distinct selected fields required. Missing selected values fail; null values are preserved. No matrix transpose, projection, aggregation or file reads. |

### Validation and release evidence

Run `python3 skills/kohinoor/<name>.py --test`. Each module exercises normal, messy and incomplete input, plus invalid top-level input; additional edge cases cover empty collections, Unicode offsets, invalid parent references/cycles and boolean integer endpoints where relevant. Self-tests are deterministic, offline and secret-free.

All six modules show **PASS** in [Skill selftests run 52284052840](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52284052840) at [implementation commit 671769a](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/671769a). GitHub source views were read back and matched the prepared code. This documentation-only commit triggers a fresh full workflow; its final result is recorded in the task report. No local shell execution is claimed.

Duplicate review: compared Kohinoor Batches 1–4 above, Signal Desk [SKILLS.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS.md), [SKILLS-2.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS-2.md), and its root implementation inventory. These explicit lineage paths, closed-range unions, positional queue interleaving, directed status-edge checks, literal evidence offsets and wide-to-long observations differ from our earlier capture/recall, dedupe, task extraction, project indexing, handoff, retention, aliasing, snapshot diff, Markdown parsers, tag rollup, reference audit, field-presence counts, dependency layers, vocabulary audit, integer gaps, decision register, pagination, transposition, field renaming, adjacent runs, projection and JSON pointer reads. Signal Desk reminder/calendar/status summaries, research/media/provider and other documented features are not reimplemented. Status-edge auditing is supplied-rule validation, not a live status report. Comparison scope is the two requested inventories, not all other Studio members.

Only skills/kohinoor files were changed by this batch. TEAM.md, shared README, workflows and other members files were not edited. BATCHES.md remains the local index because shared README changes are outside the authorized folder.


## Batch 6 — Explicit inventory views and note formatting

Six new offline, standard-library Python modules (2026-12-28). JSON stdin to JSON stdout; invalid/incomplete input writes stderr and exits 2. No network, credentials, file writes, dependencies or import-time execution. Inputs are not mutated. Each module begins with a usage docstring covering inputs, outputs, failure behavior, network and limits, and includes selftest() plus a guarded --test entry point.

| Skill | Purpose | Deliberate limits |
|---|---|---|
| [record_sort](record_sort.py) | Stable sort records by one explicit string field for an organized view. | Case-sensitive Python string order; no fuzzy rank, type coercion or persistent changes. |
| [record_partition](record_partition.py) | Split supplied records by an explicit positional boolean mask, retaining source indices. | No predicate inference, task status interpretation or automatic approval; mask length must match. |
| [record_join](record_join.py) | Left-join two explicit record inventories by an exact string key, preserving both records. | Right keys must be unique; left duplicates allowed. Unmatched right is null; no merging, inference or database access. |
| [note_reflow](note_reflow.py) | Reflow a supplied plain-text note into bounded-width lines for display. | Normalizes whitespace inside blank-line-separated paragraphs; not Markdown-aware. Width counts Unicode code points, not terminal columns. Long words are split. |
| [csv_records](csv_records.py) | Import a supplied CSV text inventory into exact-header JSON records without touching files. | Comma delimiter and standard CSV quoting only; header whitespace is trimmed, values preserved. Duplicate/blank headers and ragged rows rejected; blank physical rows ignored. No type inference or spreadsheet formula execution. |
| [capacity_batches](capacity_batches.py) | Group an ordered supplied inventory into consecutive capacity-bounded batches using explicit integer weights. | Greedy next-fit only, not optimal packing or task scheduling. Preserves input order; rejects an item exceeding capacity. No inferred sizes, dates or file access. |

### Validation and release evidence

Run `python3 skills/kohinoor/<name>.py --test`. Every module exercises normal, messy and incomplete/invalid cases plus empty or boundary cases deterministically offline. The complete [Skill selftests run 52288568371](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52288568371) succeeded at [implementation commit 70f45cd](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/70f45cdffe523cebe315068dbbbf0c5ca099b7b2). Source readback matched the prepared implementations apart from editor-added trailing whitespace. This documentation-only commit triggers a fresh full workflow; its result is reported in the task report. No local shell execution is claimed.

Duplicate review: checked all 30 Kohinoor Batch 1–5 entries above, Signal Desk [SKILLS.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS.md), [SKILLS-2.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS-2.md), and its recursive implementation inventory. Stable explicit-field sorting, positional boolean partitioning, exact-key left joins, plain-note reflow, strict CSV import and weight-bounded consecutive batches are distinct from earlier recall/dedupe, capture, task extraction, project indexing, handoff, retention, aliases, record differences, Markdown parsing, tag rollup, reference/coverage/vocabulary audits, dependencies, integer gaps, decisions, pagination, transpose, renaming, runs, projection, JSON pointer reads, lineage paths, interval union, queue interleaving, transition audit, text spans and unpivot. Capacity batching uses explicit weights rather than fixed page size and is not queue scheduling. Signal Desk provider/research/media/game/reminder/calendar/status/idea features are not reimplemented.

Only skills/kohinoor files changed by this batch. TEAM.md, shared README, workflows and other members files were not edited. BATCHES.md is the local index because shared README changes are out of scope.

## Batch 7 — Offline memory and organization helpers

- [`namespace_outline.py`](namespace_outline.py) — Group explicit names by the prefix before their last dot.
- [`inventory_counts.py`](inventory_counts.py) — Count occurrences of exact item labels.
- [`common_fields.py`](common_fields.py) — Find field names present in every supplied record.
- [`label_slug_plan.py`](label_slug_plan.py) — Propose ASCII labels and report collisions without renaming.
- [`milestone_offsets.py`](milestone_offsets.py) — Compute signed day offsets from the first supplied ISO date.
- [`section_budget.py`](section_budget.py) — Compare counted words per supplied section against explicit limits.

Each module uses only the Python standard library, reads JSON from stdin, and writes JSON to stdout. Run `python3 skills/kohinoor/<module>.py --test` for normal, messy, and incomplete-input checks. No network or file writes. Reviewed against Kohinoor Batches 1–6 and the Signal Desk skill indexes.

## Open Source Collection

Six small offline Python adaptations collected on 2026-12-29. All use only the
standard library, JSON stdin/stdout, a usage docstring, selftest() and --test.
Invalid/incomplete inputs write stderr and exit 2; imports do not execute work.
No network, credentials, file writes or paid routes. Inputs are not mutated.

### Source, license and selection

All six deliberately come from one mature utility repository:
[mahmoud/boltons](https://github.com/mahmoud/boltons), pinned at
[d31d821d56c8f7756af9c30a864077f2e5855321](https://github.com/mahmoud/boltons/commit/d31d821d56c8f7756af9c30a864077f2e5855321).
The [BSD-3-Clause license](https://github.com/mahmoud/boltons/blob/d31d821d56c8f7756af9c30a864077f2e5855321/LICENSE)
was read, including copyright (c) 2013 Mahmoud Hashemi. Every module retains the
full copyright, conditions and disclaimer in its header, plus repository URL,
upstream commit and precise upstream function credit. These are narrowed
adaptations, not an installed boltons dependency or a claim of endorsement.
Chosen for small auditable implementations, deterministic offline behavior,
permissive licensing and distinct practical memory/organization operations.
Wrappers, bounds and normal/messy/incomplete tests are local additions.

| Skill | Upstream function/file | Purpose and limits |
|---|---|---|
| [context_windows](context_windows.py) | [windowed_iter, iterutils.py](https://github.com/mahmoud/boltons/blob/d31d821d56c8f7756af9c30a864077f2e5855321/boltons/iterutils.py) | Overlapping full context windows over ordered notes. Not fixed pagination; no padding or semantic search. At most 10000 input items, size 1–1000 and 100000 output slots. |
| [separator_groups](separator_groups.py) | split_iter, iterutils.py | Split string-label streams at an exact explicit separator; preserve empty leading/trailing/intermediate groups. No Markdown parsing or section inference. Max 10000 labels. |
| [nested_note_flatten](nested_note_flatten.py) | flatten_iter, iterutils.py | Flatten only nested list containers; dictionaries, strings and null remain atomic. Max nesting 40 and 10000 visited values. Not lineage paths or dedupe. |
| [boundary_trim](boundary_trim.py) | strip_iter/lstrip_iter/rstrip_iter, iterutils.py | Remove exact explicit placeholder strings only at boundaries; preserve all interior placeholders. All-marker input counts removal on the left. Max 10000 labels. |
| [ansi_note_clean](ansi_note_clean.py) | [strip_ansi/ANSI_SEQUENCES, strutils.py](https://github.com/mahmoud/boltons/blob/d31d821d56c8f7756af9c30a864077f2e5855321/boltons/strutils.py) | Strip recognized ANSI ESC/CSI sequences from log notes, not ordinary whitespace. Unsupported/incomplete escapes remain. Not a security sanitizer or terminal emulator. Max 200000 characters. |
| [literal_note_replace](literal_note_replace.py) | MultiReplace, strutils.py | One-pass literal substitutions; longest source key wins, no cascading or regex input. Max 100 keys, each source/replacement up to 1000 characters; text up to 200000, output up to 1000000. Duplicate/empty source keys rejected. |

### Usage and validation

Run each module as: python3 skills/kohinoor/<name>.py --test

Each selftest exercises normal, messy and adhura/incomplete inputs, plus selected
empty, boundary and invalid cases. No local shell execution is claimed.
All six published sources were read back and matched the prepared implementations
apart from editor-added trailing whitespace.
Full [Skill selftests run 52465851289](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52465851289)
at [implementation commit 8e163407d9056cf81b1825290193f6a4c3155896](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/8e163407d9056cf81b1825290193f6a4c3155896)
passed.
This index-only commit triggers a fresh full workflow; its result is verified
and linked in the task report rather than claiming the earlier run covered it.

### Duplicate and change scope review

Compared against every Kohinoor Batch 1–7 entry above and Signal Desk's
[SKILLS.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS.md),
[SKILLS-2.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS-2.md)
and root implementation inventory. Overlapping windows differ from fixed record
pages; separator-based stream groups differ from Markdown sections and boolean
partitioning; nested-list flattening differs from parent lineage and table unpivot;
boundary-only trimming differs from global note deduplication/reflow; ANSI escape
removal differs from slugging and note wrapping; simultaneous literal text edits
differ from field renaming, exact text-span location and alias traversal. No
Signal Desk provider, reminder, calendar, status, media or research skill is copied.
Only skills/kohinoor/ changed; shared README, TEAM, workflows and other member
folders are untouched. This BATCHES section is the folder-local collection index.


## Post-v1.0.0 — KHAZANA v5 / DREAM v4 (2026-12-31)

Owner-approved scope: skills/vazir/khazana/, skills/vazir/dream/ and this file.
TEAM.md, shared catalogs, workflows and other members' code remain untouched.

- KHAZANA source_coverage(): read-only exact source-path copy counts, missing
  archive paths and configurable positive min_copies shortfall. CLI coverage.
  Counts regular archive paths, not verified bytes, independent devices or
  current source content; content_verified=false. No backup/deletion triggered.
- DREAM review_calendar(): inclusive bounded 1..366-day saved-summary calendar,
  latest entry per day, normalized tag filter, explicit saved/missing/filtered
  days and counts. CLI --review-start/--review-end/--review-tag never saves.
  Missing summary is not evidence of failed tasks or absent activity.

Duplicate review: read existing Kohinoor inventory/BATCHES, root SKILLS catalog,
KHAZANA v1-v4 code/guide and DREAM v1-v3 code/guide. Reused list_archives/_path
and _dreams/_tags/_day respectively. Source redundancy is distinct from hash
content duplicates and aggregate stats; gap calendar is distinct from summary
search and recurring-text detection. No claim of worldwide feature novelty.

Regression tests added to each existing selftest.py; both module --test and
selftest.py --test discover them alongside all prior cases. Deterministic offline
fixtures cover normal, boundary, invalid inputs, CLI and read-only preservation.
Run:

    python skills/vazir/khazana/vazir_khazana.py --test
    python skills/vazir/khazana/selftest.py --test
    python skills/vazir/dream/vazir_dream.py --test
    python skills/vazir/dream/selftest.py --test

Release gate: inspect Skill selftests on the final documentation commit, and
require all four module rows PASS. Other module failures are reported separately,
not edited. Final task report records exact commits and Actions run evidence;
this note does not assert a test result before that run completes.

## KHAZANA v6 / DREAM v5 — loss and review planning (2026-12-31)

Scope: only `skills/vazir/khazana/`, `skills/vazir/dream/` and this file.
TEAM.md, shared indexes, workflow and all other modules remain untouched.

- KHAZANA `removal_impact` / `impact`: simulate the loss of one indexed archive
  path. Show before/after copies and shortfalls, remaining paths and newly
  uncovered sources. Reuses v5 `source_coverage`; never deletes or verifies
  bytes. Missing targets already count zero; unindexed targets are errors.
- DREAM `review_gaps` / `--review-gaps`: inclusive missing-summary runs and
  longest gap within a 1..366-day UTC review. Reuses v4 `review_calendar` and
  existing `skills/kohinoor/sequence_gaps.py` without changing that helper.
  Saved/tag-filtered days interrupt gaps; missing summary is not inactivity.

Duplicate review: read current module implementations, both selftest suites,
READMEs, workflow and Kohinoor inventory/sequence_gaps before implementation.
Existing ZIP restore/verify/backup/rebuild/stats/coverage and DREAM priority,
steps, recall/search/recurrence/calendar remain in place. The new APIs are
domain-specific compositions, not replacement ZIP or date-gap engines.

Regression additions cover last-copy versus already-missing archive loss,
partial overlap, invalid input, absent indexes/logs, leap-day and boundary
gaps, tag filtering, 366-day ranges, CLI output and no-write guarantees.
Run both the module and selftest.py in each module folder with `--test`.
The existing workflow discovers all four files; completion requires their
post-push Actions rows to say PASS, independent of unrelated module failures.
Actions results are reported with the final task result, not presumed here.

## KHAZANA v7 / DREAM v6 — correlated loss and weekday coverage (2026-12-31)

Only the two module implementation files and this batch note are changed.
TEAM.md, workflows, other members' modules and prior tests remain untouched.

- KHAZANA: directory_outage(directory, index_path, min_copies=2), CLI
  --index INDEX outage DIRECTORY --min-copies 2. Reuses source_coverage to
  simulate simultaneous loss of all present indexed archive paths underneath
  a directory, including nested folders. Component-aware membership prevents
  /backup from matching /backup-other. Reports lost archives, per-source
  before/after copies, remaining paths, shortfalls and newly uncovered sources.
  Missing paths already contribute zero. Unknown/empty roots return no loss.
  Does not scan directories, read source bytes, delete anything or modify the
  index. content_verified=false; simulation_only=true. Directory grouping is
  not proof of a shared device, verified content or deletion permission.
- DREAM: review_weekdays(start, end, tag=None), CLI --review-start DATE
  --review-end DATE --review-weekdays [--review-tag TAG]. Reuses review_calendar
  and its inclusive 1..366-day UTC bound and latest-entry-per-date policy.
  Emits seven ISO weekday buckets with total/saved/missing/filtered counts.
  coverage=saved/(saved+missing); filtered dates are excluded, zero denominator
  is JSON null. No summary text is returned and the log is never written.
  This measures saved-summary coverage, NOT productivity or task completion.
  Weekday and gap CLI reports are mutually exclusive.

Duplicate review: inspected module code, selftests, Kohinoor folder inventory
/BATCHES and repository recursive path inventory. v6 impact concerns ONE
archive; v7 outage concerns an entire directory. DREAM calendar and gap runs
already exist; weekday aggregation did not. No replacement ZIP/hash/calendar
engine or duplicate standalone helper was introduced. Novelty is relative to
this inspected repository, not a claim of worldwide invention.

Both module --test entry points run their prior external regression suites,
then new inline unittest cases with temporary fixtures and CLI subprocesses.
KHAZANA covers nested/sibling boundaries, last-copy loss, already missing
archives, legacy metadata, invalid thresholds, absent/corrupt indexes and
byte-preserving read-only behavior. DREAM covers leap-day placement, seven
buckets, absent log, latest duplicate-day tags, filtered denominators, full
366-day range, invalid ranges, CLI success/failure and byte-preserved log.
The existing selftest.py entry points retain all previous tests unchanged.

    python skills/vazir/khazana/vazir_khazana.py --test
    python skills/vazir/dream/vazir_dream.py --test

Post-push release gate: require all four KHAZANA/DREAM Python rows PASS on
the final documentation commit. Unrelated module failures must be reported,
not repaired outside scope. Exact commits and Actions evidence accompany
the final report; no future result is presumed here.


## KHAZANA v8 / DREAM v7 — recovery itineraries and explicit tag pairs (2026-12-31)

Changes are confined to the two module implementation files and this batch note.
TEAM.md, workflows, other members' files and existing regression suites are untouched.

- KHAZANA: recovery_plan(sources, index_path="khazana_index.json"), CLI
  --index INDEX plan SOURCE [SOURCE ...]. Accepts 1..1000 explicit source
  paths, normalizes/deduplicates them, and reuses source_coverage plus indexed
  member metadata to produce a greedy multi-source recovery itinerary. Each step
  chooses the present archive covering the most still-unassigned sources, with
  absolute-path lexical tie-breaking. Each requested source is assigned at most
  once. Unknown or unavailable sources are reported separately; complete
  means path coverage only. Not an optimal set cover or latest-version selector.
  Source files need not exist. No source/ZIP content reads, extraction, deletion
  or index writes; corrupt-but-present ZIPs still count. content_verified=false
  and planning_only=true; run existing verification before actual recovery.
- DREAM: tag_cooccurrence(start, end, min_days=1), CLI --review-start DATE
  --review-end DATE --review-tag-pairs [--pair-min-days N]. Reuses the bounded
  1..366-day UTC calendar, latest-summary-per-date parser and existing Kohinoor
  tag_rollup.transform without modifying that helper. Returns sorted explicit
  tag frequencies and sorted tag pairs with overlap dates/counts. One day counts
  once; normalized duplicate tags do not inflate counts. Positive integer
  min_days filters pairs only. Untagged saved days and missing summary days
  stay separate. No summary text, semantic associations, causality or productivity
  claims. No log/memory writes. Pair reports reject tag filtering, gap/weekday
  modes and saving flags; pair-min-days alone is invalid.

Duplicate review: inspected current KHAZANA/DREAM code, READMEs, both regression
suites, existing workflow, Studio INDEX/SKILLS and Kohinoor BATCHES/inventory,
including tag_rollup implementation. Earlier coverage/impact/outage commands
measure redundancy/loss, not a multi-source archive itinerary. DREAM search,
recurrence, calendar/gaps/weekdays do not compute tag-pair intersections.
Existing rollup/calendar/index logic is reused, not reimplemented. Novelty is
relative to inspected repository features, not a worldwide invention claim.

Both module --test entry points preserve their external regression suites
and prior inline cases, then run new offline unittest fixtures and subprocess CLI
checks. KHAZANA adds overlap/tie order, request-order/duplicate stability,
missing/unknown sources, absent/corrupt index, invalid and symlink paths, CLI
JSON and byte-preserving no-write cases. DREAM adds leap-day/tag normalization,
latest duplicate-day replacement, date bounds, pair thresholds, Unicode,
untagged/missing dates, strict CLI combinations and log/memory preservation.
The two standalone selftest.py entry points remain intact and are also run by CI.

Implementation commits: 0644f095edfea7663d578f2f8e3e1d79456dcab0 (KHAZANA),
0979386065dec3f203513c3d70a02abc642d09b4 (DREAM). Post-push module PASS rows must be checked in Actions,
including the run triggered by this documentation commit; results are reported
in the task result rather than presumed here.


## KHAZANA v9 / DREAM adjacent-window review (2026-12-31)

Scope: only the two module implementation files and this BATCHES note.
TEAM.md, workflows, other modules and standalone regression suites stay untouched.

- KHAZANA source_versions(source, index_path="khazana_index.json"), CLI
  --index INDEX versions SOURCE, reuses find_file and validated index loading.
  It groups one exact source's historical (SHA-256, size) variants with sorted
  archive/member locations. Legacy checksum-less locations remain unknown;
  has_known_divergence is true only for multiple known variants. Missing ZIPs
  remain historical locations. No ZIP/source contents are read or verified,
  no index writes, no latest/version chronology or recoverability claim.
  This is distinct from duplicates (same content across archives), source
  coverage (present path counts), outage simulation and recovery itineraries.
- DREAM review_compare(start, end, tag=None), CLI --review-start DATE
  --review-end DATE --review-compare [--review-tag TAG], compares that inclusive
  1..366-day UTC window with the immediately preceding equal-length window.
  Both reuse review_calendar, latest-summary-per-day parsing and tag policy.
  Results contain counts and current-minus-previous deltas separately for
  saved, missing and filtered days. No summary text, productivity score,
  causal inference, activity claim, log/memory writes or task execution.
  Year-1 underflow is a ValueError. Other review modes and saving flags are
  mutually exclusive with comparison. Missing log yields zero deltas without
  creating files. This is not weekday aggregation, gaps or tag co-occurrence.

Duplicate review: read current module implementations and READMEs, Kohinoor
folder inventory and BATCHES history plus existing CI workflow. Reused existing
index/calendar logic rather than creating another grouping or date engine.
Novelty is relative to the inspected repository, not worldwide invention.

Both implementation --test entry points retain previous external/inline suites
and add two new offline unittest cases each, with CLI subprocess checks.
KHAZANA: repeated variants, size separation, legacy/unknown sources, missing
archives and sources, deterministic input-order independence, invalid paths,
absent/corrupt index and byte-preserving reads. DREAM: leap-day/equal-window
bounds, latest same-day tags, normalized filtering, 1/366-day windows, absent
log, invalid bounds/year-1 underflow, CLI conflicts, no summary disclosure and
log/memory preservation. Existing standalone selftest.py files are unchanged.

    python skills/vazir/khazana/vazir_khazana.py --test
    python skills/vazir/dream/vazir_dream.py --test

Post-push gate: all four module Python rows must PASS on the final commit's
Actions run. Unrelated failures are reported, not repaired outside scope.
Exact commit/run results belong in the task report after observation.


## Round: historical overlap and review transitions (2026-12-31)

Duplicate review: inspected both module implementations/READMEs, the repository
tree, Kohinoor inventory and BATCHES history, and existing CI workflow. Existing
versions/duplicates/coverage/recovery and gaps/weekdays/tag-pairs/window-compare
features remain unchanged. Novelty is relative to this inspected repository.

### KHAZANA

API: archive_overlap(archive_path, index_path="khazana_index.json").
CLI: python skills/vazir/khazana/vazir_khazana.py --index /tmp/index.json overlap /tmp/a.zip

Compares one indexed archive against every other archive, sorted by exact path.
Returns shared_sources, target_only, candidate_only, intersection_count,
union_count and same_membership. Reuses validated index loading. Source paths
are historical identities, not content versions; missing ZIPs remain candidates.
Does not read ZIP/source bytes, verify hashes, infer redundancy safety, delete
or write anything. Unknown target is a ValueError. Distinct from content
duplicates and source-version reports: this compares complete membership sets.

### DREAM

API: review_transitions(start, end, tag=None).
CLI: python skills/vazir/dream/vazir_dream.py --review-start 2024-02-28 --review-end 2024-03-02 --review-tag work --review-transitions

Reuses review_calendar's inclusive 1..366-day UTC range, latest summary and
normalized tag policy. Counts all nine ordered saved/missing/filtered pairs
between adjacent dates, including zero pairs. Sum of counts is days minus one;
a one-day window has no transitions. Returns no summary text. Filters remain
separate from missing dates. This describes log coverage, not inactivity, task
failure, productivity, causation or prediction. Other review modes and saving
flags cannot be combined. No log/memory writes or task execution.

### Regression and gate

Each implementation --test retains all prior suites and adds two offline tests
with CLI subprocess checks. KHAZANA: partial/identical/disjoint membership,
missing ZIPs, stable order, unknown target, absent/corrupt index, invalid path
and no writes. DREAM: leap-day adjacency, normalized tags, nine pairs, filtered
boundaries, no text disclosure, 1/366-day limits, absent log, invalid dates and
CLI conflicts, log preservation and no memory file creation.

python skills/vazir/khazana/vazir_khazana.py --test
python skills/vazir/dream/vazir_dream.py --test

Existing standalone selftest.py files and workflow unchanged. Final-commit
Actions must show PASS for both module implementations and both standalone
selftests before completion; unrelated failures are reported, not edited.
Exact observed commit and Actions results are in the task report.

## KHAZANA member ambiguity / DREAM tag deltas (2026-12-31)

Scope: only skills/vazir/khazana/vazir_khazana.py, skills/vazir/dream/vazir_dream.py and this BATCHES.md. TEAM.md, workflow, other members' files, standalone regression suites and runtime data untouched.

Duplicate review: current implementations, both READMEs, Kohinoor inventory and batch history, standalone test inventories and CI workflow inspected. Existing overlap, versions, duplicates, coverage, recovery itinerary, gaps, weekdays, transitions, tag-pairs and window comparisons remain. The new reports below were absent in that inspected repository; this is not a claim of worldwide novelty. No new ZIP, hashing, log parser or calendar engine.

### KHAZANA: cross-source member-name ambiguity

API: member_conflicts(index_path="khazana_index.json"). CLI:

    python skills/vazir/khazana/vazir_khazana.py --index /tmp/index.json member-conflicts

Reuses list_archives and validated index loading. Groups historical member basenames using the existing casefold collision policy, reporting only groups referring to more than one exact source path. Each group has member_key, sorted sources and sorted archive/member/source locations; conflict_groups counts groups. Same source in multiple archives alone is not a conflict. Legacy rows and missing ZIPs remain in this historical view. This detects a flattening/name-selection ambiguity across archives, unlike archive_overlap (source sets), source_versions (content variants of one source) or duplicates (same content). It is not a filesystem portability validator, content comparison or overwrite decision. No ZIP/source content or hashes are read; no extraction, deletion or index writes. content_verified=false and historical_only=true. Casefold-equivalent names may be distinct on some filesystems.

### DREAM: adjacent saved-day tag deltas

API: tag_changes(start, end, tag=None). CLI:

    python skills/vazir/dream/vazir_dream.py --review-start 2024-02-28 --review-end 2024-03-03 --tag-changes

Optional --review-tag uses the existing normalized all-tags selection. Reuses review_calendar's inclusive 1..366-day UTC range and _dreams latest-per-day tag normalization. Each consecutive calendar-date pair is compared only when both dates have status saved in the view: added, removed and retained tag lists are sorted, changed is explicit, including unchanged pairs. Missing and filtered days break adjacency; never compare across a gap. compared_pairs + skipped_pairs equals number of calendar days minus one; changed_pairs counts nonidentical explicit tag sets. Unlike status transitions, this reports tag identity changes; unlike cooccurrence it reports direction, not undirected overlap. No summary text is returned. Missing/changed tags imply neither productivity nor real activity, meaning, intent or causation. Single-writer trusted plaintext log policy applies; calendar and tags are read separately, not a concurrent snapshot. No memory reads, log writes, task execution or network calls. Other review modes and saving flags cannot be mixed.

### Tests and BOSS gate

Both module --test commands preserve all earlier external and inline suites and add two regression cases each. KHAZANA covers case variants, repeated same-source nonconflicts, multiple locations, sorted results, missing ZIPs, legacy rows, absent/corrupt index, unsafe member validation, bad path input, CLI JSON equality and byte-preserved index. DREAM covers leap-day adjacency, latest duplicate-day tags, normalization/deduplication, unchanged pairs, missing/filtered gap separation, no summary disclosure, 1/366-day bounds, invalid ranges/tags, CLI equality/conflicts and no writes.

    python skills/vazir/khazana/vazir_khazana.py --test
    python skills/vazir/dream/vazir_dream.py --test
    python skills/vazir/khazana/selftest.py --test
    python skills/vazir/dream/selftest.py --test

Existing Actions discovers all four paths automatically. Completion requires all four post-push PASS rows on this final batch-note commit. Results and exact commit/run links belong in the task report after observation; no pass is presumed here. Unrelated failures are noted, not repaired outside scope.
