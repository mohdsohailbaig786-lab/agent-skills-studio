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
