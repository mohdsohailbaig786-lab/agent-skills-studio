# Shaheen batches

## Batch 1

Six prompt skills; example checks are manual.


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


## Open Source Collection

Six small offline Python utilities adapted from [mahmoud/boltons](https://github.com/mahmoud/boltons), BSD-3-Clause, Copyright (c) 2013 Mahmoud Hashemi. Pinned upstream commit: [d31d821d56c8f7756af9c30a864077f2e5855321](https://github.com/mahmoud/boltons/commit/d31d821d56c8f7756af9c30a864077f2e5855321); source: boltons/strutils.py. Full BSD notice is retained in every module.

- [find_hashtags](find_hashtags.py): Extract Unicode hashtag words, excluding URL anchors; not social metadata generation.
- [a10n](a10n.py): Build numeronym abbreviations such as internationalization -> i18n; not transliteration.
- [strip_ansi](strip_ansi.py): Remove complete ANSI escape sequences; not a terminal emulator or general sanitizer.
- [unwrap_text](unwrap_text.py): Join hard-wrapped lines while retaining paragraph breaks; not sentence segmentation.
- [human_readable_list](human_readable_list.py): Render a sequence using an Oxford comma and conjunction; not grammatical parallelism repair.
- [ellipsize](ellipsize.py): Bound preview text length with an ellipsis; not summarization.

Each module begins with usage, input/output, failure and network documentation and supports selftest() / --test. New deterministic normal, messy, incomplete and failure checks are included; no network or third-party packages are needed.

Novelty: reviewed Shaheen batches 1–7, the six existing Python utilities, and Signal Desk SKILLS.md, SKILLS-2.md and file inventory. These functions extract hashtags (not generate social metadata), abbreviate numeronyms (not romanize), strip ANSI (not strip punctuation), unwrap hard-wrapped paragraphs (not repair sentence boundaries), format a human-readable list (not repair grammatical parallelism), and truncate a bounded preview (not summarize).

Limitations: regex hashtags are not a full social-platform parser; numeronyms count code points; ANSI stripping preserves incomplete escapes and is not a security sanitizer; unwrapping preserves empty paragraphs; list formatting is English-default and does not validate every argument; ellipsize may hard-cut an oversized token.

Validation: skill-selftests.yml executes these --test cases on push; consult the Actions run for the exact commit. Green Python tests do not validate the older manual prompt examples.

### Round 2 — 2026-12-29

Six additional small offline Python skills from two NEW MIT-licensed repositories (no boltons reuse):

- [humanize](humanize.py): Render underscore-delimited field labels, removing a trailing _id; not prose simplification.
- [dasherize](dasherize.py): Replace literal underscores with hyphens, preserving all other text; not URL slug generation.
- [levenshtein_distance](levenshtein_distance.py): Count minimum character insertions, deletions and substitutions between two short strings.
- [hamming_distance](hamming_distance.py): Count positional character mismatches plus unmatched trailing characters; not edit alignment.
- [soundex](soundex.py): Build a four-character Soundex phonetic key; English-oriented and not transliteration.
- [match_rating_codex](match_rating_codex.py): Build an alphabetic Match Rating phonetic code; distinct from Soundex and not semantic matching.

Sources pinned to upstream file commits:
- [jpvanhal/inflection](https://github.com/jpvanhal/inflection), [1d1699df2a988bc3038326d1663ee2510df33a69](https://github.com/jpvanhal/inflection/blob/1d1699df2a988bc3038326d1663ee2510df33a69/inflection/__init__.py), MIT; Janne Vanhala.
- [jamesturk/jellyfish](https://github.com/jamesturk/jellyfish), [c8fb4f86708522af264e445d3d5417750baa6607](https://github.com/jamesturk/jellyfish/blob/c8fb4f86708522af264e445d3d5417750baa6607/python/jellyfish/_jellyfish.py), MIT; James Turk.

Every module retains the complete upstream MIT notice, source link and pinned commit in its header, a purpose/usage/input/output/failure/network docstring, selftest() and --test CLI. Adaptations add strict string validation and standalone JSON CLIs; jellyfish's internal deprecation warning is omitted. Only standard library; no network, packages, keys or import-time work.

Novelty review: compared Batches 1–7, Open Source Collection, current Shaheen file inventory (including camel_to_snake, snake_to_pascal, ordinal_label, punctuation_tokens, text_slug and word_boundary_preview), and Signal Desk SKILLS.md, SKILLS-2.md, root file inventory and signal_combo_skills.py function inventory. Identifier-case conversions and ordinal labels were excluded as duplicates. Humanize formats field labels, not plain-language prose; dasherize replaces only underscores, unlike slug normalization; Levenshtein measures insert/delete/substitute edits, while Hamming measures positional mismatches including extra trailing characters. Soundex and Match Rating are distinct phonetic coding schemes, neither transliteration nor summarization. No Signal Desk or other studio-member files changed.

Tests: each new module includes labeled normal, messy and incomplete checks plus invalid-type failure checks. Match Rating also rejects an empty string explicitly. Run python3 skills/shaheen/NAME.py --test. These are deterministic offline tests; skill-selftests.yml on push is the execution evidence (see final commit's Actions run), not an independent validation of older manual prompts.

Limits: English-oriented phonetic heuristics are not identity evidence; strings are Unicode code points, not grapheme clusters. Levenshtein has quadratic time cost, so use short inputs. Case/spacing differences are retained by distance functions; no implicit cleaning. Humanize removes a literal trailing _id and can lose identifier capitalization. Dasherize is not a URL sanitizer. Match Rating requires alphabetic input after removing literal spaces; empty/non-alphabetic input raises ValueError.

## Post-v1.0.0 LANGUAGE / PROFILES companions — 2026-12-31

Scope: only skills/shaheen changed. Existing implementations live under
skills/vazir/language and skills/vazir/profiles, outside this round's allowed
write scope. These are opt-in companions, NOT replacement core versions or
new Vazir routes; LANGUAGE v27 and PROFILES v3 remain unchanged.

Novelty check: inspected repository overview, Shaheen inventory/BATCHES,
LANGUAGE v27 source and guide, PROFILES v3 source and guide, and CI discovery.
LANGUAGE already fills templates; the new preflight compares placeholder names
AND repeated counts across source/localized text without rendering it.
PROFILES already exports a whole profile; the new share view uses an explicit
settings-key allowlist and excludes identity, memory, tags and extensions.
These do not duplicate sentiment, normalization, full export, diff or merge.

- [language_placeholder_audit.py](language_placeholder_audit.py): named-field
  parity, missing/extra multiplicity, literal escaped braces, Unicode names,
  case-sensitive matching; malformed or unsupported fields fail closed.
  CLI: python3 skills/shaheen/language_placeholder_audit.py '{name}: {n}' '{n}: {name}'
  Exit 0 = parity, 1 = mismatch, 2 = invalid usage/template. Not translation QA.
- [profiles_share_view.py](profiles_share_view.py): share_view(profile, keys=())
  accepts a decoded v1 profile export and returns a detached settings-only view
  plus missing requested keys. Empty allowlist shares nothing. Selected nested
  values are included IN FULL; inspect them for secrets. Not anonymization,
  authentication, encryption, or an importable backup. No storage/user changes.
  CLI: python3 skills/shaheen/profiles_share_view.py --keys language < profile.json
  Python: share_view(json.loads(profiles.export_json('demo')), ['language'])

Each contains selftest() and supports --test. Tests cover multilingual/empty
inputs, invalid types/syntax/schema, repeated fields, escaped braces, missing
keys, finite JSON, excluded fields, and deep-copy independence. All offline,
stdlib-only, synthetic inputs; no private data or network. Existing CI discovers
every Python file recursively; no workflow changes required. Completion evidence
is the exact pushed commit's Actions summary, not this document or an old green
run. The round gate requires these two new modules and the original LANGUAGE /
PROFILES selftests to PASS; unrelated failures must be reported separately.


## Next-level LANGUAGE / PROFILES companions — 2026-12-31

Scope: this round may edit skills/vazir or add companions. Chose two opt-in
companions under skills/shaheen to preserve legacy behavior and public routes.
TEAM.md, workflows and other members' files are unchanged.

Novelty review: inspected the recursive repository inventory, LANGUAGE source
(functions through v27), PROFILES v3 source/selftests, existing placeholder audit,
settings share view and Shaheen batches. Existing LANGUAGE fills templates and
compares placeholder counts, but does not audit sibling UI keyboard mnemonics.
Existing PROFILES exports, diffs and merges profiles; share_view selects settings,
but none checks a consumer's nested settings type/required-key contract.
Unicode controls, balanced brackets and existing manual glossary prompts were
not duplicated. These additions are preflights, not new core version numbers.

- [language_mnemonics.py](language_mnemonics.py): audit localized sibling-menu
  labels using an explicit ampersand dialect. Handles && literal escapes,
  dangling/invalid markers, more than one mnemonic per label, casefold/NFC
  sibling collisions, Unicode letters/numbers and combining marks. Output uses
  label indexes and original code-point offsets. Does not render, translate,
  rewrite, parse HTML entities or certify accessibility/platform behavior.
  Python: audit(['&Open', '&Options']). CLI takes a JSON string array.
- [profiles_settings_contract.py](profiles_settings_contract.py): validate a
  decoded v1 export against an explicit list of settings path/type rules.
  Exact path arrays avoid dotted-key ambiguity; required defaults true;
  optional-missing, missing, blocked ancestors and type-mismatch are distinct.
  Boolean is not numeric; numbers must be finite. Diagnostics never include
  values (paths can themselves be private). Extra settings are allowed.
  No storage, active-user switch, imports, writes or automatic repair.
  Python: validate(profile, [{'path': ['ui', 'size'], 'type': 'integer'}]).
  CLI stdin: {"profile": <decoded export>, "rules": <rule list>}.

Both modules expose selftest() and --test, use only the standard library and
synthetic offline fixtures. CLI exit 0 = pass, 1 = findings, 2 = invalid input.
Selftests cover Unicode/escaped mnemonics and collisions, malformed input,
strict boolean/numeric types, absent versus null settings, blocked ancestors,
invalid/duplicate contracts, secret-value omission and detached diagnostics.

Commands:

    python3 skills/shaheen/language_mnemonics.py --test
    python3 skills/shaheen/profiles_settings_contract.py --test
    python3 skills/vazir/language/vazir_language.py --test
    python3 skills/vazir/profiles/vazir_profiles.py --test

CI discovers both additions recursively without workflow edits. Gate evidence
must come from this round's pushed commit Actions summary: both additions plus
original LANGUAGE/PROFILES must PASS. Unrelated failures are reported separately,
not hidden or treated as a reason to change another member's code. This entry
documents the tests, not an unobserved green run; exact commit/run in final report.


## Next-level round — bidi structure and three-way settings (2026-12-31)

Scope: opt-in companions in skills/shaheen; core LANGUAGE v27 / PROFILES v3,
TEAM.md, workflows and other members' files are unchanged.

Novelty review: inspected the current LANGUAGE function inventory and
clean_text implementation, PROFILES export/diff/merge APIs, Shaheen inventory,
Batches 1–7 / open-source collections / both preceding next-level rounds, and
the repository tree for related functionality. Also read Toofan's
unicode_controls.py and Kohinoor's retention_plan.py; a generic invisible
character locator or expiry classifier would duplicate those, so neither was
added. These additions address distinct structural and reconciliation gaps.

- [language_bidi_structure.py](language_bidi_structure.py): audit explicit
  embedding/isolate pairing. PDF cannot cross isolates; PDI implicitly closes
  inner embeddings; paragraph boundaries expose unclosed openers. Returns
  codepoint offsets, matched pairs, structural findings and override positions,
  never the source text. Unlike unicode_controls this checks scope/matching,
  not just locations. Unlike clean_text it diagnoses without rewriting.
  It is NOT a full Unicode bidi renderer, overflow simulation, sanitizer,
  spoof detector or safe-display guarantee. Direction marks alone are valid.
  CLI reads text stdin; exit 0 balanced, 1 findings, 2 invalid usage/input.
- [profiles_three_way.py](profiles_three_way.py): reconcile settings in three
  same-identity v1 exports (base/local/incoming). Independent nested edits and
  concurrent object additions combine; identical edits coalesce; JSON null is
  distinct from absent; delete/edit and competing scalar/list edits conflict.
  Core merge is two-way, not common-ancestor conflict detection; settings
  contracts validate shape but do not reconcile concurrent changes.
  On any conflict settings is null and only conflict paths are returned;
  on success detached full settings are returned and may include private data.
  No memory/tags copied, no writes or active-user changes, no live-file lock.
  Caller must revalidate the base before a separately authorized save.
  Finite acyclic JSON only, string keys, nesting bounded to 32. CLI request:
  {"base": <export>, "local": <export>, "incoming": <export>} on stdin.
  Exit 0 clean, 1 conflicts, 2 invalid input. Paths may themselves be private.

Both modules expose selftest() and --test and use synthetic offline fixtures
and only stdlib. Bidi checks include Urdu/emoji offsets, nested isolates,
implicit closure, PDF scope, unmatched closers, paragraph resets and bad types.
Merge checks include nested independent edits, additions/deletions/null,
type-sensitive boolean/integer comparisons, atomic lists/scalar replacement,
detached results, no conflicting-value disclosure, malformed identities,
non-finite values, invalid keys/types, cycles and excessive nesting.

    python3 skills/shaheen/language_bidi_structure.py --test
    python3 skills/shaheen/profiles_three_way.py --test
    python3 skills/vazir/language/vazir_language.py --test
    python3 skills/vazir/profiles/vazir_profiles.py --test

Existing Skill selftests CI recursively discovers these Python files. The
completion gate requires both additions and original LANGUAGE / PROFILES to
PASS in Actions on the final pushed commit; unrelated failures are reported,
not hidden or used as a reason to alter other members' code. This entry is a
test specification, not a claim that an unobserved CI run passed. The final
report records exact commit and Actions results.


## Next-level round — numeric parity and fallback provenance (2026-12-31)

Scope: two opt-in companions under skills/shaheen. Core LANGUAGE v27 and
PROFILES v3, public routes, TEAM.md and workflows remain unchanged.
Novelty review: read current LANGUAGE function inventory, PROFILES source and
selftests, existing Shaheen BATCHES and companions, and all six member folder
inventories. Existing placeholder parity counts named fields, not numeric
literals. PROFILES diff/merge and three-way reconciliation combine exports;
none resolves a single settings path through an ordered fallback chain with
source provenance, null stopping and blocked-ancestor diagnostics. Generic
field rename, projection and alias resolution are not reimplemented.

- language_number_parity.py: audit_numbers(source, localized) compares exact
  decimal-literal multisets, including repetition, without floating-point
  rounding. Unicode decimal digits, Arabic decimal dot and Unicode minus
  normalize; order/trailing fractional zeroes do not matter. Reports only
  canonical missing/extra literals/counts, not prose. Grouping/decimal commas
  between digits and scientific notation fail closed. Not a locale parser:
  dates, IDs and fractions are components; units, percentage roles, words and
  semantic alignment are not checked. PASS does not approve a translation.
- profiles_fallback.py: resolve_setting(profiles, path) reads highest-priority
  first v1 exports. Missing paths fall through; explicit null/false/zero/empty
  values resolve and stop fallback. A non-object ancestor blocks rather than
  silently reviving defaults. Returns source, path and value-free trace; only
  the selected value is copied. Selected values and names/paths may be private.
  Does not return memory/tags/extensions, write files, switch active users,
  deep-merge profiles or resolve concurrent changes. Unique normalized names,
  finite acyclic JSON, maximum depth 32, chain 64, path 32 are validated.

Both expose selftest() and --test; stdlib only, deterministic synthetic inputs,
no network. Numeric tests cover Urdu/Devanagari digits, signed zero, precision,
repetition, unsupported syntax and wrong types. Fallback tests cover precedence,
null/false/empty, blocked ancestors, missing paths, literal slash/empty keys,
deep-copy independence, no unselected-value disclosure, malformed schemas,
duplicate identities, nonfinite values, unsupported types, cycles and limits.

    python3 skills/shaheen/language_number_parity.py --test
    python3 skills/shaheen/profiles_fallback.py --test
    python3 skills/vazir/language/vazir_language.py --test
    python3 skills/vazir/profiles/vazir_profiles.py --test

CLI JSON on stdin (API/exit codes also in each module docstring):

    printf '%s' '{"source":"2 files","localized":"۲ files"}' | python3 skills/shaheen/language_number_parity.py
    printf '%s' '{"profiles":[],"path":["language"]}' | python3 skills/shaheen/profiles_fallback.py

Numeric exits: 0 parity, 1 mismatch, 2 invalid input. Fallback exits:
0 resolved, 1 missing/blocked, 2 invalid input. These are advisory opt-in tools.
Existing recursive Skill selftests discovery runs both additions. Completion
requires both additions plus core LANGUAGE/PROFILES PASS on this round's final
pushed commit in Actions. Unrelated failures are reported separately; this
entry is not a claim of an unobserved green run. Exact commit/run: final report.


## Next-level round — rich-text parity and setting implications (2026-12-31)

Scope: two original opt-in companions in skills/shaheen. Core LANGUAGE v27 /
PROFILES v3, public routing, TEAM.md, workflows and other members stay unchanged.

Novelty review: checked the recursive repository inventory, current LANGUAGE
functions, PROFILES source, Shaheen README and earlier batches/companions.
Read placeholder parity, settings contracts, fallback and three-way merge;
also checked Toofan HTML form/heading/lang/metadata utilities and Kohinoor's
field_rename before choosing features. Existing HTML tools inventory one input;
they do not compare localization markup structure and invariant attributes.
Existing contracts validate each path's type, not implications between values.
No existing placeholder/numeric/mnemonic/bidi checker or profile diff/merge,
fallback/share/type contract is reimplemented by these additions.

- [language_markup_parity.py](language_markup_parity.py): audit(source, localized)
  compares ordered rich-text element skeletons, attribute presence and invariant
  values. Translated text/tails and title/alt/aria-label values may change;
  invariant href/id/etc may not. Findings carry child-index paths and kinds,
  not input text or attribute values. Strict XML-style fragment subset, not
  tolerant HTML: fixed tag allowlist, close every tag, escape ampersands,
  use <br/>. Declarations/comments/processing instructions rejected; bounded
  size/depth. Not a sanitizer, renderer, URL-safety or translation-quality
  checker. Equal-shaped sibling text relocation is outside its scope.
- [profiles_implications.py](profiles_implications.py): audit(profile, rules)
  evaluates explicit cross-setting WHEN-equals => REQUIRE-equals rules in a v1
  export, with literal path arrays and recursive type-sensitive JSON equality.
  Missing/blocked triggers are undetermined (not a silent PASS); nonmatching
  present triggers are inactive. Active missing/blocked/nonmatching requirements
  violate. Null/false/zero/empty remain present; bool/int and int/float differ.
  Reports only rule indices, statuses and resolution states, never names,
  paths, values, memory or tags. No mutation, writes, repair, profile switching
  or rule inference. Finite acyclic JSON and rule/path/depth bounds validated.
  Business rules are caller-supplied; no-rules is vacuously ok, not security QA.

Both expose selftest() and --test; offline standard library only, synthetic
fixtures. LANGUAGE tests cover multilingual text, ordered nesting/siblings,
attributes, entity decoding, value-free diagnostics, malformed/unsupported
markup and size/depth bounds. PROFILES tests cover the implication truth table,
missing/blocked paths, literal Unicode/slash/dot/empty keys, strict nested types,
nonmutation, diagnostic privacy, cycles/nonfinite/invalid JSON and limits.

    python3 skills/shaheen/language_markup_parity.py --test
    python3 skills/shaheen/profiles_implications.py --test
    python3 skills/vazir/language/vazir_language.py --test
    python3 skills/vazir/profiles/vazir_profiles.py --test

CLI: one JSON request on stdin; stdout is JSON. Both exit 0 on passing audit,
1 on findings/violated/undetermined rules, 2 on invalid requests. Examples:

    printf '%s' '{"source":"<b>Hello</b>","localized":"<b>سلام</b>"}' | python3 skills/shaheen/language_markup_parity.py
    printf '%s' '{"profile":{"version":1,"name":"demo","memory":{},"settings":{"mode":"voice","voice":{"enabled":true}}},"rules":[{"when":{"path":["mode"],"equals":"voice"},"require":{"path":["voice","enabled"],"equals":true}}]}' | python3 skills/shaheen/profiles_implications.py

The existing recursive Skill selftests workflow discovers both additions.
Completion requires both additions AND original LANGUAGE / PROFILES selftests
PASS in Actions on the final pushed commit. Unrelated failures are reported
separately, not hidden or used to change another member's module. This entry
specifies the gate, not an unobserved run; exact commit and observed Actions
results belong in the final round report.


## Next-level round — lossless byte chunks and change policy (2026-12-31)

Scope: original opt-in LANGUAGE / PROFILES companions under skills/shaheen.
Core LANGUAGE v27, PROFILES v3, TEAM.md, workflows and sibling modules unchanged.
Novelty review: inspected current core function inventories/source, all existing
Shaheen companions and BATCHES, member folder inventories, ellipsize and
unwrap_text. Truncation drops text and unwrap changes whitespace; neither
partitions exact input to byte budgets. Existing profile diff/merge, contract,
implication, fallback and three-way tools do not authorize a settings delta
against default-deny allow/deny subtree policies. No duplicate tool added.

- [language_byte_chunks.py](language_byte_chunks.py): chunk(text, max_bytes=1024)
  returns nonempty UTF-8 byte-bounded slices with codepoint start/end offsets,
  byte counts and original text. Joining slices reconstructs exact input,
  including Urdu/Hindi, emoji, combining marks, whitespace and NUL. Prefer
  last whitespace inside a full window; split long words when needed. Reject
  invalid limits, surrogates or any codepoint larger than limit. This is NOT
  model-token counting or grapheme segmentation: clusters/CRLF may split.
  Results contain original private text. CLI stdin: {"text":"a bcdef","max_bytes":4}.
  Exit 0 success, 2 invalid request.
- [profiles_change_policy.py](profiles_change_policy.py): audit(before, after,
  allowed, denied=None) reviews settings-only changes in same-identity v1
  decoded exports. Default deny; allowed paths grant subtrees; denied paths
  override grants, including protected descendants of atomic replacements.
  Existing objects recurse; added/deleted objects and arrays are atomic.
  Allowed children never permit replacing a parent. Null differs from missing;
  equality distinguishes bool/int/float. Diagnostics show operations and paths,
  not values, names or memory; paths may themselves be private. No writes or
  import authorization: memory/metadata are outside this settings-only audit.
  Finite JSON, depth 32, 10000 values/export, max 128 paths/policy; duplicate
  paths, malformed exports/identities and invalid types rejected. CLI stdin:
  {"before":<export>,"after":<export>,"allowed":[["ui"]],"denied":[["ui","secret"]]}.
  Exit 0 allowed, 1 blocked, 2 invalid request. Revalidate live data before save.

Both expose selftest() and --test, use only stdlib and synthetic offline data.
Tests cover exact reconstruction/offsets/byte budgets, Unicode and invalid
limits, default-deny/grants/overrides, ancestor replacement protection,
null/missing and strict equality, literal keys, privacy/nonmutation, cycles,
nonfinite values and bounds. Run from repo root:

    python3 skills/shaheen/language_byte_chunks.py --test
    python3 skills/shaheen/profiles_change_policy.py --test
    python3 skills/vazir/language/vazir_language.py --test
    python3 skills/vazir/profiles/vazir_profiles.py --test

Existing recursive Skill selftests CI discovers both additions. The round is
complete only when both companions AND original LANGUAGE/PROFILES PASS on the
final pushed commit in Actions. Unrelated failures are noted, not repaired in
other members' files. This entry specifies tests, not unobserved PASS results;
exact commit and verified Actions results are recorded in the final report.


## Next-level round — Unicode equivalence collisions (2026-12-31)

Scope: one original opt-in text/language companion, language_unicode_collisions.py,
and this batch log only. No TEAM.md, core, workflow, README or sibling edits.

Novelty review: checked the repository skill catalog, all six member inventories,
current LANGUAGE v27 function inventory/source, Shaheen BATCHES and existing
companions, and Kohinoor label_slug_plan source. Slug planning lowercases and
replaces non-ASCII runs; mnemonic auditing compares explicit ampersand markers
within menu labels. Neither audits arbitrary labels under selectable Unicode
canonical/compatibility equivalence. Existing text cleaning is lossy rewriting;
this companion is a read-only preflight and does not duplicate that behavior.

API: audit(labels, form="NFC", casefold=False); run(payload) accepts the same
fields in a JSON object. NFC/NFD canonical equivalence is distinct from optional
NFKC/NFKD compatibility equivalence; casefold is also explicit opt-in. Reports
stable original-index collision groups, distinct label counts, changed indexes,
label count and the runtime Unicode database version. Exact repeats alone are
not collisions; repeats remain included when distinct equivalent labels collide.
Empty strings, Urdu/Hindi, combining marks, Hangul and emoji are accepted.
No label or normalized key is emitted. Input labels are never modified or saved.

CLI reads JSON from stdin, for example:

    echo '{"labels":["A","a"],"casefold":true}' | python3 skills/shaheen/language_unicode_collisions.py
    python3 skills/shaheen/language_unicode_collisions.py --test

Exit 0 means no distinct-label collision under the chosen policy, 1 means a
collision, 2 means invalid input. Strict input: list of at most 1024 strings,
100000 total code points, 2000000 stdin characters; reject surrogate code points,
unknown request fields, invalid forms and non-boolean casefold. Error messages
never echo labels, invalid values or raw JSON. Standard library only; offline.

selftest() and --test run 12 unittest methods with canonical composition and
reordering, Hangul, all four forms, compatibility/casefold opt-ins, stable group
ordering, repeated/empty labels, no visual-confusable or locale claims, privacy,
nonmutation, invalid input and exact bounds. CLI subprocess cases verify JSON,
exit codes 0/1/2, generic diagnostics and oversized-input rejection. Fixtures are
synthetic, not account text. The existing recursive Skill selftests workflow
automatically discovers this file; no workflow edits are needed.

Limits: this is not visual-confusable detection, security authorization, locale
collation, accent stripping, translation, grapheme segmentation or a sanitizer.
Unicode equivalence does not prove labels are interchangeable for a product.
Compatibility/case folding may intentionally collapse meaningful distinctions;
callers choose the policy. Runtime Unicode version is reported for reproducibility.
Index/count output still reveals dataset shape. It performs no replacement,
slugging, filesystem operation, network request or automatic collision repair.

Gate: on the final pushed commit, Actions must show the new companion's --test
PASS. Also inspect existing Shaheen/LANGUAGE results and record any unrelated
failure without modifying another member's files. This entry records test design,
not an unobserved success; commit IDs and observed Actions evidence belong in
the final round report.
