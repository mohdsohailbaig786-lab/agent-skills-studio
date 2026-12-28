# Shaheen batches

## Batch 1

Six prompt skills; example checks are manual.

- [constraint_ledger](constraint_ledger.md)
- [acceptance_cases](acceptance_cases.md)
- [workstream_splitter](workstream_splitter.md)
- [assumption_register](assumption_register.md)
- [evidence_matrix](evidence_matrix.md)
- [release_handoff](release_handoff.md)

## Batch 2

Six new text/language prompt skills (2026-12-28). Each includes Instructions and an Example check with expected behavior and failure criteria. All checks are manual; no Python --test interface or automated PASS is claimed.

- [plain_language_rewrite](plain_language_rewrite.md)
- [negation_scope_audit](negation_scope_audit.md)
- [glossary_lock](glossary_lock.md)
- [pronoun_reference_repair](pronoun_reference_repair.md)
- [quote_fidelity_guard](quote_fidelity_guard.md)
- [accessible_link_labels](accessible_link_labels.md)

Novelty review: checked Signal Desk SKILLS.md / SKILLS-2.md and repository file list, plus all six Studio member folders and existing Shaheen prompts. These address prose editing, semantic scope, terminology, reference ambiguity, quotation fidelity and link wording rather than the existing brief/planning/evidence skills.

## Batch 3

Six new text/language prompt skills (2026-12-28). Each has Instructions and an Example check with expected behavior, PASS/FAIL criteria and an edge case. Checks are manual specifications, not executed independent tests.

- [sentence_boundary_repair](sentence_boundary_repair.md)
- [parallel_list_repair](parallel_list_repair.md)
- [register_shift](register_shift.md)
- [idiom_literalizer](idiom_literalizer.md)
- [heading_hierarchy_repair](heading_hierarchy_repair.md)
- [tone_risk_spotter](tone_risk_spotter.md)

Novelty review: compared Shaheen Batch 1–2 prompts and brief_rescue.md with Signal Desk SKILLS.md / SKILLS-2.md and its repository tree. New scopes are sentence segmentation, grammatical parallelism, social register, idiom interpretation, heading nesting and tone risk; these are distinct from earlier planning, evidence, terminology, quotation, reference and link-label work. No Signal Desk code or other member files changed.
