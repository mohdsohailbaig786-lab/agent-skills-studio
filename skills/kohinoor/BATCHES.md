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
