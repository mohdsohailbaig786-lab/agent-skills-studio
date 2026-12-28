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

## Batch 4

Six new text/language prompt skills (2026-12-28). Each contains Instructions, an Example check, expected behavior, PASS/FAIL criteria and an edge check. These are manual review specifications, not executed independent tests.

- [tense_aspect_guard](tense_aspect_guard.md)
- [presupposition_audit](presupposition_audit.md)
- [speech_act_mapper](speech_act_mapper.md)
- [modifier_attachment_probe](modifier_attachment_probe.md)
- [ellipsis_recovery](ellipsis_recovery.md)
- [connective_relation_check](connective_relation_check.md)

Novelty review: compared Shaheen Batch 1–3 entries and brief_rescue.md with Signal Desk SKILLS.md, SKILLS-2.md and its file tree. New scopes are temporal tense/aspect commitments, linguistic presuppositions, communicative acts, modifier attachment, grammatical ellipsis and discourse connective relations. These are distinct from prior planning/assumption bookkeeping, pronoun resolution, negation, tone, register, sentence segmentation and summarization/conversion utilities. No other member skill files or Signal Desk files changed.

Validation limits: skill-selftests.yml runs Python selftests and lists Markdown files as manual instruction skills; a green workflow is not proof that these prompt examples were independently executed.


## Batch 5

Six new text/language prompt skills (2026-12-28), each with Instructions, Example check, expected behavior, PASS/FAIL criteria and an edge check. Checks are manual specifications, not executed independent tests.

- [deictic_anchor_check](deictic_anchor_check.md)
- [homograph_reading_probe](homograph_reading_probe.md)
- [scalar_implicature_guard](scalar_implicature_guard.md)
- [focus_particle_scope](focus_particle_scope.md)
- [countability_repair](countability_repair.md)
- [use_mention_distinction](use_mention_distinction.md)

Novelty review: compared Shaheen Batch 1–4 inventory and brief_rescue.md against Signal Desk SKILLS.md, SKILLS-2.md and its repository file listing. Distinct scopes: deictic anchors (not timezone conversion), lexical homographs (not idioms), cancellable scalar inferences (not presupposition or negation), focus-particle associates (not modifier attachment), count/mass noun senses, and linguistic use versus mention (not quote fidelity). No other member skill files or Signal Desk files changed.

Validation limits: skill-selftests.yml checks Python selftests and inventories Markdown prompts as manual skills; success does not certify these examples as executed model tests.


## Batch 6

Six new text/language prompt skills (2026-12-28). Each contains Instructions, Example check, expected behavior, PASS/FAIL criteria and an edge check. These are manual specifications, not independently executed model tests.

- [vocative_comma_guard](vocative_comma_guard.md)
- [restrictive_relative_guard](restrictive_relative_guard.md)
- [comparative_basis_probe](comparative_basis_probe.md)
- [reduplication_reading](reduplication_reading.md)
- [affix_boundary_probe](affix_boundary_probe.md)
- [collocation_fit_check](collocation_fit_check.md)

Novelty review: compared Shaheen Batch 1–5 inventory and brief_rescue.md against Signal Desk SKILLS.md, SKILLS-2.md and its repository file listing. New scopes: vocative punctuation (not sentence segmentation), restrictive versus supplementary relative clauses (referent set, not modifier attachment), comparative reference bases (not evidence gathering), purposeful reduplication (not duplicate removal), morphological bracketing (not homograph reading or script conversion), and lexical collocations (not register or parallel lists). No other member skill files or Signal Desk files changed.

Validation limits: skill-selftests.yml runs Python selftests and lists Markdown prompts as manual instruction skills. A successful workflow does not establish that these prompt examples were independently executed.

## Batch 7

Six standalone language prompt skills. The examples are manual checks, not executable self-tests.

- [exception_binding](exception_binding.md)
- [inclusive_disjunction_check](inclusive_disjunction_check.md)
- [comparative_baseline_check](comparative_baseline_check.md)
- [conditional_direction_check](conditional_direction_check.md)
- [reported_certainty_check](reported_certainty_check.md)
- [sequence_dependency_check](sequence_dependency_check.md)
