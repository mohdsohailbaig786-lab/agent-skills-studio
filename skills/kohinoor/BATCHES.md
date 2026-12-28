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
| [markdown_sections](markdown_sections.py) | Outline ATX headings with line numbers and heading paths, excluding fenced code. A narrow parser, not full CommonMark: no Setext headings, indented-code or HTML-block interpretation. Unclosed fences hide the remaining text. |
| [checklist_audit](checklist_audit.py) | Audit explicit unordered Markdown checkboxes into done/open/blank groups, with source lines; ignore fenced code. No prose-to-task extraction, numbered lists, HTML or full CommonMark parsing. |
| [tag_rollup](tag_rollup.py) | Invert supplied tags into record-ID lists and counts; trim/casefold tags, count repeated tags once per record, report empty tag lists. No semantic tag generation, note deduplication or source inventory scanning. |

### Validation and review evidence

Every module has a usage docstring, a `selftest()`, a guarded `--test` entry point and deterministic normal, messy and incomplete-input cases. Alias resolution also tests cycle rejection. Imports have no operational side effects. Inputs are not mutated. No external dependency or service is needed.

All six module selftests: **PASS**, verified in [Skill selftests run 52260949907](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52260949907) at [d1c8eca](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/d1c8ecaa465c0f9651502471bb717675e9d5e80e). This run predates this documentation-only update; the final documentation commit triggers a fresh full workflow.

Implementation commits: [retention_plan](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/43aa9118afa1520f0dc6e2ec47d7430b5802ec94), [alias_resolve](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/500d03cc43568ba2b617b6c8f688b9162e86186f), [record_diff](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/75d0cbdd21019fbe21134d0d2e1738558508229c), [markdown_sections](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/22fa3b94c348937a3fa46c7b06926ad885e2a827), [tag_rollup](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/877f4ce1db81f9e98f098ea6c10716cd77b1dd09), [checklist_audit](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/d1c8ecaa465c0f9651502471bb717675e9d5e80e).

Duplicate review: checked Studio member inventories and the Signal Desk SKILLS.md / SKILLS-2.md linked by SKILL_FORMAT.md. These are explicit structured-data organization operations, separate from Batch 1 capture/recall/dedupe/commitment extraction/project indexing/handoff formatting and from Signal Desk reminder, calendar and status features. This batch changes only skills/kohinoor; shared README, TEAM.md, workflow and other members' files remain untouched.
