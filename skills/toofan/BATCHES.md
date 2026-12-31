<!-- Open Source Collection source: https://github.com/anthropics/skills ; credit: Anthropic and contributors ; upstream: 2c5958ecac7cee2b583967a2c4981d0f4a75c579 ; Apache-2.0 notice: see ANTHROPIC_APACHE_LICENSE.txt. Existing batch records retain their original provenance. -->
# Toofan batches

## Batch 1 — Web research utilities

- [source_dedupe](source_dedupe.py)
- [claim_citations](claim_citations.py)
- [source_conflicts](source_conflicts.py)
- [constraint_matrix](constraint_matrix.py)
- [freshness_check](freshness_check.py)
- [link_health](link_health.py)

Each module runs offline and supports `--test`.

## Batch 2 — Offline web/data inspection

- [http_headers](http_headers.py)
- [sitemap_locations](sitemap_locations.py)
- [csv_formula_audit](csv_formula_audit.py)
- [robots_inventory](robots_inventory.py)
- [jsonl_shape](jsonl_shape.py)
- [html_metadata](html_metadata.py)

All six are standard-library-only, offline stdin-to-JSON tools with usage docstrings, side-effect-free imports, `selftest()` and `--test`. Each selftest covers normal, messy and incomplete/failure input. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six PASS in [Skill selftests run #60](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52260445954), [tested source commit](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/bf40ca30ad7c464c04f6dfebd2f1fc15202afdc2). The run reports all 40 Python skills PASS.

Scope/limits: headers parses one saved block, not a full HTTP exchange; sitemap accepts XML urlset/sitemapindex, rejects DTD/entities and does not crawl; CSV formula audit is a prefix heuristic (negative numbers may be flagged), not a sanitizer; robots inventory preserves groups/directives but makes no allow/deny decision; JSONL shape profiles only top-level keys (standard JSON duplicate-key handling: last value wins); HTML metadata reads saved source only, never executes JavaScript or resolves relative canonical hrefs.

Duplicate review: compared all six studio member inventories and Signal Desk root plus SKILLS.md/SKILLS-2.md. These tools inspect saved HTTP/XML/CSV/robots/JSONL/HTML data; they do not replicate existing evidence checks, URL tracking cleanup, news retrieval, calculator, text summaries, memory tools, graphics or media tools. No Signal Desk code copied.

Only skills/toofan changed for this batch; shared README and TEAM.md intentionally untouched.

## Batch 3 — Offline saved-data utilities

- [har_timings](har_timings.py) — Summarize saved HAR entry timings without URLs or headers.
- [dotenv_key_audit](dotenv_key_audit.py) — Audit dotenv key names and duplicate lines; never emit values.
- [unicode_controls](unicode_controls.py) — Locate invisible Unicode formatting and control codepoints, without echoing text.
- [cookie_flags](cookie_flags.py) — Inventory security attributes on saved Set-Cookie lines without exposing cookie values.
- [json_pointer](json_pointer.py) — Resolve an RFC 6901 plain JSON Pointer in a supplied JSON envelope.
- [markdown_fences](markdown_fences.py) — Inventory fenced code blocks and identify unclosed fences in saved Markdown.

All six use only the standard library and run offline with side-effect-free imports, usage docstrings, stdin-to-JSON CLIs, selftest() and --test. Each includes three deterministic tests: normal, messy and incomplete/failure. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six PASS in [Skill selftests run #109](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52263511771), [tested source commit](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/d6557d889e9bf64c1d802123856ac072e989331d). Workflow status: Success (14s), verified 2026-12-28. Initial fence-source escaping defect was corrected before this successful run.

Limits: HAR consumes saved JSON and aggregates nonnegative finite entry time fields only, not waterfall/network analysis; dotenv audits key syntax and duplicate line locations, not shell expansion or multiline values; Unicode audit reports Cf/Cc except tab/CR/LF, not every visual confusable; cookie flags inventory uses simple semicolon splitting and is not a browser cookie validator or security guarantee; JSON Pointer supports plain RFC 6901 pointers, not URI fragments, patches or schema validation (duplicate object keys follow standard JSON last-value behavior); Markdown fences support top-level fences with up to three leading spaces, not nested blockquotes/lists or full CommonMark parsing. All tools process stdin in memory; use trusted-size inputs. JSON Pointer returns the selected value: do not commit private input/output. Cookie and dotenv tools omit values.

Duplicate review: checked Toofan batches 1–2 plus Signal Desk root inventory and SKILLS.md/SKILLS-2.md. These six inspect saved timings, dotenv key structure, Unicode controls, cookie attributes, JSON pointer paths and Markdown fences, rather than earlier citation/conflict/freshness checks, HTTP header parsing, CSV auditing, robots/sitemap/JSONL/HTML profiling or Signal Desk retrieval/media/calendar/calculation/link-cleanup functions. No Signal Desk code copied.

Scope: only skills/toofan changed; TEAM.md, shared indexes and other member files untouched by this batch. This BATCHES.md section is the batch index.


## Batch 4 — Offline structured-source inspection

- [json_duplicate_keys](json_duplicate_keys.py) — Detect repeated JSON member names without returning values.
- [xml_namespaces](xml_namespaces.py) — Inventory XML namespace declarations, including rebinding.
- [html_form_fields](html_form_fields.py) — Inventory static HTML controls without field values.
- [ini_sections](ini_sections.py) — Inventory INI sections and explicitly declared option names.
- [tsv_width_audit](tsv_width_audit.py) — Report TSV records whose width differs from the first record.
- [webvtt_cues](webvtt_cues.py) — Extract WebVTT timing ranges without caption bodies.

All six are standard-library-only, offline stdin-to-JSON modules with side-effect-free imports, usage docstrings, selftest() and --test. Each has three deterministic cases: normal, messy and incomplete/failure. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six individually PASS in [Skill selftests run #160](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52266798996), workflow skill-selftests.yml, Status Success, total duration 18s, verified 2026-12-28. [Tested source commit 748978c](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/748978c). No local test execution is claimed; the existing GitHub Actions workflow ran the offline tests.

Limits: JSON duplicate names are reported in parser traversal order, not JSON paths; key names may be sensitive. XML inventories declarations, not scope/schema, and rejects DTD/entities. HTML uses tolerant static parsing, not JavaScript, browser validation, form association or option extraction. INI uses case-sensitive ConfigParser syntax, rejects exact duplicate names, disables interpolation, and deliberately uses the stdlib internal section mapping to exclude inherited DEFAULT keys. TSV checks widths only, not formulas/types; empty records are skipped, trailing empty cells counted, and ending physical line numbers reported. WebVTT is a timing-line scanner rather than full grammar validation: NOTE blocks are skipped, caption text/settings and overlaps are not validated. Incomplete HTML is tolerated rather than invented. All tools hold trusted-size input in memory; names/namespace URIs can be sensitive, so do not commit private inputs or outputs.

Duplicate review: compared Toofan BATCHES.md batches 1–3 and folder inventory with Signal Desk root inventory and SKILLS.md/SKILLS-2.md. These inspect duplicate JSON members, namespace declarations, form controls, INI structure, TSV widths and caption timings; they do not reproduce earlier JSONL shape/JSON Pointer, sitemap extraction, HTML metadata, CSV formula auditing or Signal Desk retrieval/calendar/media generation tools. No Signal Desk code copied.

Scope: only skills/toofan changed for this batch. This folder-local index is updated; shared README.md, TEAM.md and other members' files are intentionally untouched.

## Batch 5 — Offline structural data audits

- [url_query_keys](url_query_keys.py) — Inventory decoded query-key occurrences in a supplied absolute HTTP(S) URL; never output values.
- [html_heading_outline](html_heading_outline.py) — Inventory heading start tags and levels from saved HTML without returning heading text.
- [csv_header_duplicates](csv_header_duplicates.py) — Find repeated nonempty normalized header names in the first CSV record; ignore data rows.
- [json_depth_profile](json_depth_profile.py) — Count JSON containers and scalar leaves and maximum nesting depth without emitting keys or values.
- [email_mime_inventory](email_mime_inventory.py) — Inventory MIME tree media types from saved email text without headers, addresses, filenames or payloads.
- [text_newline_audit](text_newline_audit.py) — Count CRLF, lone LF and lone CR line terminators in saved text and detect mixed line endings.

All six are standard-library-only offline stdin-to-JSON modules with usage docstrings, side-effect-free imports, selftest() and --test. Each has three deterministic tests: normal, messy and incomplete/empty input. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six individually PASS in [Skill selftests run #196](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52282091824), workflow skill-selftests.yml, Status Success, total duration 16s; verified 2026-12-28. [Tested source commit bedb980](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/bedb980). Tests executed by GitHub Actions, not locally.

# Toofan batches

## Batch 1 — Web research utilities

- [source_dedupe](source_dedupe.py)
- [claim_citations](claim_citations.py)
- [source_conflicts](source_conflicts.py)
- [constraint_matrix](constraint_matrix.py)
- [freshness_check](freshness_check.py)
- [link_health](link_health.py)

Each module runs offline and supports `--test`.

## Batch 2 — Offline web/data inspection

- [http_headers](http_headers.py)
- [sitemap_locations](sitemap_locations.py)
- [csv_formula_audit](csv_formula_audit.py)
- [robots_inventory](robots_inventory.py)
- [jsonl_shape](jsonl_shape.py)
- [html_metadata](html_metadata.py)

All six are standard-library-only, offline stdin-to-JSON tools with usage docstrings, side-effect-free imports, `selftest()` and `--test`. Each selftest covers normal, messy and incomplete/failure input. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six PASS in [Skill selftests run #60](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52260445954), [tested source commit](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/bf40ca30ad7c464c04f6dfebd2f1fc15202afdc2). The run reports all 40 Python skills PASS.

Scope/limits: headers parses one saved block, not a full HTTP exchange; sitemap accepts XML urlset/sitemapindex, rejects DTD/entities and does not crawl; CSV formula audit is a prefix heuristic (negative numbers may be flagged), not a sanitizer; robots inventory preserves groups/directives but makes no allow/deny decision; JSONL shape profiles only top-level keys (standard JSON duplicate-key handling: last value wins); HTML metadata reads saved source only, never executes JavaScript or resolves relative canonical hrefs.

Duplicate review: compared all six studio member inventories and Signal Desk root plus SKILLS.md/SKILLS-2.md. These tools inspect saved HTTP/XML/CSV/robots/JSONL/HTML data; they do not replicate existing evidence checks, URL tracking cleanup, news retrieval, calculator, text summaries, memory tools, graphics or media tools. No Signal Desk code copied.

Only skills/toofan changed for this batch; shared README and TEAM.md intentionally untouched.

## Batch 3 — Offline saved-data utilities

- [har_timings](har_timings.py) — Summarize saved HAR entry timings without URLs or headers.
- [dotenv_key_audit](dotenv_key_audit.py) — Audit dotenv key names and duplicate lines; never emit values.
- [unicode_controls](unicode_controls.py) — Locate invisible Unicode formatting and control codepoints, without echoing text.
- [cookie_flags](cookie_flags.py) — Inventory security attributes on saved Set-Cookie lines without exposing cookie values.
- [json_pointer](json_pointer.py) — Resolve an RFC 6901 plain JSON Pointer in a supplied JSON envelope.
- [markdown_fences](markdown_fences.py) — Inventory fenced code blocks and identify unclosed fences in saved Markdown.

All six use only the standard library and run offline with side-effect-free imports, usage docstrings, stdin-to-JSON CLIs, selftest() and --test. Each includes three deterministic tests: normal, messy and incomplete/failure. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six PASS in [Skill selftests run #109](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52263511771), [tested source commit](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/d6557d889e9bf64c1d802123856ac072e989331d). Workflow status: Success (14s), verified 2026-12-28. Initial fence-source escaping defect was corrected before this successful run.

Limits: HAR consumes saved JSON and aggregates nonnegative finite entry time fields only, not waterfall/network analysis; dotenv audits key syntax and duplicate line locations, not shell expansion or multiline values; Unicode audit reports Cf/Cc except tab/CR/LF, not every visual confusable; cookie flags inventory uses simple semicolon splitting and is not a browser cookie validator or security guarantee; JSON Pointer supports plain RFC 6901 pointers, not URI fragments, patches or schema validation (duplicate object keys follow standard JSON last-value behavior); Markdown fences support top-level fences with up to three leading spaces, not nested blockquotes/lists or full CommonMark parsing. All tools process stdin in memory; use trusted-size inputs. JSON Pointer returns the selected value: do not commit private input/output. Cookie and dotenv tools omit values.

Duplicate review: checked Toofan batches 1–2 plus Signal Desk root inventory and SKILLS.md/SKILLS-2.md. These six inspect saved timings, dotenv key structure, Unicode controls, cookie attributes, JSON pointer paths and Markdown fences, rather than earlier citation/conflict/freshness checks, HTTP header parsing, CSV auditing, robots/sitemap/JSONL/HTML profiling or Signal Desk retrieval/media/calendar/calculation/link-cleanup functions. No Signal Desk code copied.

Scope: only skills/toofan changed; TEAM.md, shared indexes and other member files untouched by this batch. This BATCHES.md section is the batch index.


## Batch 4 — Offline structured-source inspection

- [json_duplicate_keys](json_duplicate_keys.py) — Detect repeated JSON member names without returning values.
- [xml_namespaces](xml_namespaces.py) — Inventory XML namespace declarations, including rebinding.
- [html_form_fields](html_form_fields.py) — Inventory static HTML controls without field values.
- [ini_sections](ini_sections.py) — Inventory INI sections and explicitly declared option names.
- [tsv_width_audit](tsv_width_audit.py) — Report TSV records whose width differs from the first record.
- [webvtt_cues](webvtt_cues.py) — Extract WebVTT timing ranges without caption bodies.

All six are standard-library-only, offline stdin-to-JSON modules with side-effect-free imports, usage docstrings, selftest() and --test. Each has three deterministic cases: normal, messy and incomplete/failure. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six individually PASS in [Skill selftests run #160](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52266798996), workflow skill-selftests.yml, Status Success, total duration 18s, verified 2026-12-28. [Tested source commit 748978c](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/748978c). No local test execution is claimed; the existing GitHub Actions workflow ran the offline tests.

Limits: JSON duplicate names are reported in parser traversal order, not JSON paths; key names may be sensitive. XML inventories declarations, not scope/schema, and rejects DTD/entities. HTML uses tolerant static parsing, not JavaScript, browser validation, form association or option extraction. INI uses case-sensitive ConfigParser syntax, rejects exact duplicate names, disables interpolation, and deliberately uses the stdlib internal section mapping to exclude inherited DEFAULT keys. TSV checks widths only, not formulas/types; empty records are skipped, trailing empty cells counted, and ending physical line numbers reported. WebVTT is a timing-line scanner rather than full grammar validation: NOTE blocks are skipped, caption text/settings and overlaps are not validated. Incomplete HTML is tolerated rather than invented. All tools hold trusted-size input in memory; names/namespace URIs can be sensitive, so do not commit private inputs or outputs.

Duplicate review: compared Toofan BATCHES.md batches 1–3 and folder inventory with Signal Desk root inventory and SKILLS.md/SKILLS-2.md. These inspect duplicate JSON members, namespace declarations, form controls, INI structure, TSV widths and caption timings; they do not reproduce earlier JSONL shape/JSON Pointer, sitemap extraction, HTML metadata, CSV formula auditing or Signal Desk retrieval/calendar/media generation tools. No Signal Desk code copied.

Scope: only skills/toofan changed for this batch. This folder-local index is updated; shared README.md, TEAM.md and other members' files are intentionally untouched.

## Batch 5 — Offline structural data audits

- [url_query_keys](url_query_keys.py) — Inventory decoded query-key occurrences in a supplied absolute HTTP(S) URL; never output values.
- [html_heading_outline](html_heading_outline.py) — Inventory heading start tags and levels from saved HTML without returning heading text.
- [csv_header_duplicates](csv_header_duplicates.py) — Find repeated nonempty normalized header names in the first CSV record; ignore data rows.
- [json_depth_profile](json_depth_profile.py) — Count JSON containers and scalar leaves and maximum nesting depth without emitting keys or values.
- [email_mime_inventory](email_mime_inventory.py) — Inventory MIME tree media types from saved email text without headers, addresses, filenames or payloads.
- [text_newline_audit](text_newline_audit.py) — Count CRLF, lone LF and lone CR line terminators in saved text and detect mixed line endings.

All six are standard-library-only offline stdin-to-JSON modules with usage docstrings, side-effect-free imports, selftest() and --test. Each has three deterministic tests: normal, messy and incomplete/empty input. Run `python3 skills/toofan/<name>.py --test`.

# Toofan batches

## Batch 1 — Web research utilities

- [source_dedupe](source_dedupe.py)
- [claim_citations](claim_citations.py)
- [source_conflicts](source_conflicts.py)
- [constraint_matrix](constraint_matrix.py)
- [freshness_check](freshness_check.py)
- [link_health](link_health.py)

Each module runs offline and supports `--test`.

## Batch 2 — Offline web/data inspection

- [http_headers](http_headers.py)
- [sitemap_locations](sitemap_locations.py)
- [csv_formula_audit](csv_formula_audit.py)
- [robots_inventory](robots_inventory.py)
- [jsonl_shape](jsonl_shape.py)
- [html_metadata](html_metadata.py)

All six are standard-library-only, offline stdin-to-JSON tools with usage docstrings, side-effect-free imports, `selftest()` and `--test`. Each selftest covers normal, messy and incomplete/failure input. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six PASS in [Skill selftests run #60](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52260445954), [tested source commit](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/bf40ca30ad7c464c04f6dfebd2f1fc15202afdc2). The run reports all 40 Python skills PASS.

Scope/limits: headers parses one saved block, not a full HTTP exchange; sitemap accepts XML urlset/sitemapindex, rejects DTD/entities and does not crawl; CSV formula audit is a prefix heuristic (negative numbers may be flagged), not a sanitizer; robots inventory preserves groups/directives but makes no allow/deny decision; JSONL shape profiles only top-level keys (standard JSON duplicate-key handling: last value wins); HTML metadata reads saved source only, never executes JavaScript or resolves relative canonical hrefs.

Duplicate review: compared all six studio member inventories and Signal Desk root plus SKILLS.md/SKILLS-2.md. These tools inspect saved HTTP/XML/CSV/robots/JSONL/HTML data; they do not replicate existing evidence checks, URL tracking cleanup, news retrieval, calculator, text summaries, memory tools, graphics or media tools. No Signal Desk code copied.

Only skills/toofan changed for this batch; shared README and TEAM.md intentionally untouched.

## Batch 3 — Offline saved-data utilities

- [har_timings](har_timings.py) — Summarize saved HAR entry timings without URLs or headers.
- [dotenv_key_audit](dotenv_key_audit.py) — Audit dotenv key names and duplicate lines; never emit values.
- [unicode_controls](unicode_controls.py) — Locate invisible Unicode formatting and control codepoints, without echoing text.
- [cookie_flags](cookie_flags.py) — Inventory security attributes on saved Set-Cookie lines without exposing cookie values.
- [json_pointer](json_pointer.py) — Resolve an RFC 6901 plain JSON Pointer in a supplied JSON envelope.
- [markdown_fences](markdown_fences.py) — Inventory fenced code blocks and identify unclosed fences in saved Markdown.

All six use only the standard library and run offline with side-effect-free imports, usage docstrings, stdin-to-JSON CLIs, selftest() and --test. Each includes three deterministic tests: normal, messy and incomplete/failure. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six PASS in [Skill selftests run #109](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52263511771), [tested source commit](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/d6557d889e9bf64c1d802123856ac072e989331d). Workflow status: Success (14s), verified 2026-12-28. Initial fence-source escaping defect was corrected before this successful run.

Limits: HAR consumes saved JSON and aggregates nonnegative finite entry time fields only, not waterfall/network analysis; dotenv audits key syntax and duplicate line locations, not shell expansion or multiline values; Unicode audit reports Cf/Cc except tab/CR/LF, not every visual confusable; cookie flags inventory uses simple semicolon splitting and is not a browser cookie validator or security guarantee; JSON Pointer supports plain RFC 6901 pointers, not URI fragments, patches or schema validation (duplicate object keys follow standard JSON last-value behavior); Markdown fences support top-level fences with up to three leading spaces, not nested blockquotes/lists or full CommonMark parsing. All tools process stdin in memory; use trusted-size inputs. JSON Pointer returns the selected value: do not commit private input/output. Cookie and dotenv tools omit values.

Duplicate review: checked Toofan batches 1–2 plus Signal Desk root inventory and SKILLS.md/SKILLS-2.md. These six inspect saved timings, dotenv key structure, Unicode controls, cookie attributes, JSON pointer paths and Markdown fences, rather than earlier citation/conflict/freshness checks, HTTP header parsing, CSV auditing, robots/sitemap/JSONL/HTML profiling or Signal Desk retrieval/media/calendar/calculation/link-cleanup functions. No Signal Desk code copied.

Scope: only skills/toofan changed; TEAM.md, shared indexes and other member files untouched by this batch. This BATCHES.md section is the batch index.


## Batch 4 — Offline structured-source inspection

- [json_duplicate_keys](json_duplicate_keys.py) — Detect repeated JSON member names without returning values.
- [xml_namespaces](xml_namespaces.py) — Inventory XML namespace declarations, including rebinding.
- [html_form_fields](html_form_fields.py) — Inventory static HTML controls without field values.
- [ini_sections](ini_sections.py) — Inventory INI sections and explicitly declared option names.
- [tsv_width_audit](tsv_width_audit.py) — Report TSV records whose width differs from the first record.
- [webvtt_cues](webvtt_cues.py) — Extract WebVTT timing ranges without caption bodies.

All six are standard-library-only, offline stdin-to-JSON modules with side-effect-free imports, usage docstrings, selftest() and --test. Each has three deterministic cases: normal, messy and incomplete/failure. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six individually PASS in [Skill selftests run #160](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52266798996), workflow skill-selftests.yml, Status Success, total duration 18s, verified 2026-12-28. [Tested source commit 748978c](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/748978c). No local test execution is claimed; the existing GitHub Actions workflow ran the offline tests.

Limits: JSON duplicate names are reported in parser traversal order, not JSON paths; key names may be sensitive. XML inventories declarations, not scope/schema, and rejects DTD/entities. HTML uses tolerant static parsing, not JavaScript, browser validation, form association or option extraction. INI uses case-sensitive ConfigParser syntax, rejects exact duplicate names, disables interpolation, and deliberately uses the stdlib internal section mapping to exclude inherited DEFAULT keys. TSV checks widths only, not formulas/types; empty records are skipped, trailing empty cells counted, and ending physical line numbers reported. WebVTT is a timing-line scanner rather than full grammar validation: NOTE blocks are skipped, caption text/settings and overlaps are not validated. Incomplete HTML is tolerated rather than invented. All tools hold trusted-size input in memory; names/namespace URIs can be sensitive, so do not commit private inputs or outputs.

Duplicate review: compared Toofan BATCHES.md batches 1–3 and folder inventory with Signal Desk root inventory and SKILLS.md/SKILLS-2.md. These inspect duplicate JSON members, namespace declarations, form controls, INI structure, TSV widths and caption timings; they do not reproduce earlier JSONL shape/JSON Pointer, sitemap extraction, HTML metadata, CSV formula auditing or Signal Desk retrieval/calendar/media generation tools. No Signal Desk code copied.

Scope: only skills/toofan changed for this batch. This folder-local index is updated; shared README.md, TEAM.md and other members' files are intentionally untouched.

## Batch 5 — Offline structural data audits

- [url_query_keys](url_query_keys.py) — Inventory decoded query-key occurrences in a supplied absolute HTTP(S) URL; never output values.
- [html_heading_outline](html_heading_outline.py) — Inventory heading start tags and levels from saved HTML without returning heading text.
- [csv_header_duplicates](csv_header_duplicates.py) — Find repeated nonempty normalized header names in the first CSV record; ignore data rows.
- [json_depth_profile](json_depth_profile.py) — Count JSON containers and scalar leaves and maximum nesting depth without emitting keys or values.
- [email_mime_inventory](email_mime_inventory.py) — Inventory MIME tree media types from saved email text without headers, addresses, filenames or payloads.
- [text_newline_audit](text_newline_audit.py) — Count CRLF, lone LF and lone CR line terminators in saved text and detect mixed line endings.

All six are standard-library-only offline stdin-to-JSON modules with usage docstrings, side-effect-free imports, selftest() and --test. Each has three deterministic tests: normal, messy and incomplete/empty input. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six individually PASS in [Skill selftests run #196](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52282091824), workflow skill-selftests.yml, Status Success, total duration 16s; verified 2026-12-28. [Tested source commit bedb980](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/bedb980). Tests executed by GitHub Actions, not locally.

Limits: query audit counts decoded key occurrences only, does not visit/clean/validate safety of URLs, and permissively decodes malformed percent escapes. HTML counts static heading start tags, not text, DOM hierarchy, accessibility or JavaScript. CSV examines only the first record, strips/casefolds names and ignores blank names; it does not audit formulas or row widths. JSON reports nested container/leaf counts (root depth zero); duplicate names follow stdlib last-value handling, nonfinite constants are rejected, and extreme nesting can fail. MIME uses the tolerant stdlib text email parser, returns media types/multipart flags and defect counts, not payloads, transfer decoding or attachment safety. Newline audit counts terminators, not visual lines or encoding; stdin universal-newline translation may normalize CRLF/CR on some systems, so use inspect(text) directly when exact terminators matter. All process trusted-size inputs in memory. Query keys, CSV names and MIME types may be sensitive: do not commit private inputs/outputs.

Duplicate review: checked Toofan batches 1–4 and folder inventory, plus Signal Desk README, SKILLS.md and SKILLS-2.md. New outputs are query-key counts (not tracking cleanup), static heading levels (not metadata/forms), normalized duplicate CSV headers (not formulas/TSV width), nested JSON depth/counts (not JSONL shape/pointers/duplicate-key detection), MIME part structure (not HTTP headers), and newline styles (not Unicode controls). No Signal Desk code copied.

Scope: this batch changes only skills/toofan. TEAM.md, shared README and other member files are untouched by this task. This folder-local BATCHES.md remains the batch index.

Batch 5 follow-up: text_newline_audit CLI now reads UTF-8 bytes directly, preserving CRLF and lone CR; the universal-newline caveat above is superseded.


## Batch 6 — Offline text and transport diagnostics

- [unified_diff_stats](unified_diff_stats.py) — Count hunk markers, added, removed and context lines in a saved unified diff.
- [gitignore_rules](gitignore_rules.py) — Inventory rule kinds in saved gitignore text without touching the filesystem.
- [percent_escape_audit](percent_escape_audit.py) — Locate malformed percent-escape starts in saved URI or form-encoded text.
- [data_uri_metadata](data_uri_metadata.py) — Report media type, base64 flag and decoded byte length from a supplied data URI, without returning payload.
- [log_level_counts](log_level_counts.py) — Count the first recognizable severity token per nonblank saved log line without emitting messages.
- [csv_dialect_probe](csv_dialect_probe.py) — Probe comma, tab, semicolon and pipe delimiters in saved tabular text and report only consistent candidate widths.

All six are standard-library-only offline stdin-to-JSON modules with usage docstrings (purpose, example, input, output, failure behavior and network requirements), side-effect-free imports, selftest() and --test. Each selftest has normal, messy and incomplete/empty cases; malformed/ambiguous inputs are included where appropriate. Run `python3 skills/toofan/<name>.py --test`.

Validation: all six individually PASS in [Skill selftests run #242](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52287044169), workflow skill-selftests.yml, Status Success, total duration 21s; verified 2026-12-28. [Tested source commit ab013d2](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/ab013d2c3ba41d1c0d82019798cc5dc31b852919). Tests ran in GitHub Actions, not locally.

Limits:
- unified_diff_stats: Line scanner, not patch validation/application; headers and text outside hunks ignored.
- gitignore_rules: Counts syntax only, never decides whether any path is ignored; no Git wildmatch or parent inheritance.
- percent_escape_audit: Reports zero-based Unicode character offsets, not byte offsets; no decoding, URL validation or safety guarantee.
- data_uri_metadata: Strict base64 and percent escapes; no content sniffing, URL fetching or attachment-safety claims. Parameter values omitted.
- log_level_counts: Case-insensitive token heuristic, not a log-format parser; a severity word in message text can be counted. WARN maps to WARNING and FATAL to CRITICAL.
- csv_dialect_probe: Needs at least two nonempty records with equal width greater than one; ambiguous candidates remain unselected. This is a heuristic, not schema validation or automatic conversion.
- All tools hold trusted-size text in memory. Data URI inspection decodes bytes in memory but emits only metadata, not payloads; it is not a sanitizer. Do not commit private inputs or outputs. Gitignore inventory strips trailing spaces for counting and does not implement escaped-space matching semantics.

Duplicate review: compared Toofan BATCHES.md batches 1–5 and folder inventory plus Signal Desk root file inventory, README.md, SKILLS.md and SKILLS-2.md. These modules add unified-diff line statistics (not structured-record comparison), gitignore syntax counts (not robots allow/deny), percent-escape validity offsets (not query-key inventory or tracking cleanup), data-URI media/size metadata (not MIME tree inventory), saved-log severity counts (not provider health or scan-event weekly totals), and tabular delimiter ambiguity (not CSV header/formula audits or TSV width checking). No Signal Desk code copied.

Scope: only skills/toofan changed for this batch. TEAM.md, shared README and other member files untouched by this task. This folder-local BATCHES.md is the batch index.
## Batch 7 — Offline web and data diagnostics

- [http_status_counts](http_status_counts.py) — Count saved HTTP response status lines.
- [csv_blank_cells](csv_blank_cells.py) — Count blank CSV cells per record without echoing data.
- [json_array_lengths](json_array_lengths.py) — Count nested JSON arrays by length without echoing values.
- [html_lang_inventory](html_lang_inventory.py) — Count explicit HTML lang attributes in saved markup.
- [markdown_link_refs](markdown_link_refs.py) — Count Markdown link-reference definitions by normalized label.
- [text_indent_profile](text_indent_profile.py) — Count nonblank lines by their leading spaces and tabs.

All six use the Python standard library, accept UTF-8 stdin and emit JSON. Run `python3 skills/toofan/<name>.py --test` for the normal, messy and incomplete fixtures. These tools inspect saved input only. The Markdown scanner is line-based, not a CommonMark parser, and may count definitions inside fenced examples.

Duplicate review: compared the Toofan batches 1–6 inventory and Signal Desk’s root, SKILLS.md and SKILLS-2.md.

Validation: see the repository Skill selftests workflow for the run covering all six modules.


## Open Source Collection

Source: https://github.com/anthropics/skills ; credit: Anthropic and upstream contributors.
Upstream commit: 2c5958ecac7cee2b583967a2c4981d0f4a75c579. License notice: Apache-2.0, AS IS, without warranties; full terms in [ANTHROPIC_APACHE_LICENSE.txt](ANTHROPIC_APACHE_LICENSE.txt). Rechecked both upstream skills/xlsx/LICENSE.txt and skills/pdf/LICENSE.txt at this commit on 2026-12-29.

- [xlsx_cached_errors](xlsx_cached_errors.py) — Compact single-file rewrite of the error-inventory concept in [xlsx/scripts/recalc.py](https://github.com/anthropics/skills/blob/2c5958ecac7cee2b583967a2c4981d0f4a75c579/skills/xlsx/scripts/recalc.py). Counts formulas and cached error-typed cells from worksheet XML using stdlib ZIP/XML; no LibreOffice or openpyxl. Does not recalculate, read display sheet names, audit all Excel error-like strings or prove formula correctness. Part names identify worksheets. Rejects oversized/duplicate-member archives and DTD/entity XML; trusted-size files only.
- [pdf_form_boxes](pdf_form_boxes.py) — Adapted from [pdf/scripts/check_bounding_boxes.py](https://github.com/anthropics/skills/blob/2c5958ecac7cee2b583967a2c4981d0f4a75c579/skills/pdf/scripts/check_bounding_boxes.py). Audits label/entry intersections and text-box height in saved upstream-format form_fields JSON. Added finite ordered-box/page/font validation and offline selftests. Touching edges are allowed; different pages are independent. Does not parse, render, fill or write PDF files; compares supplied coordinates only, capped at 1000 fields.

Both modules start with usage/source/license/upstream-commit notices, have side-effect-free imports and selftest() / --test entry points. No network, keys or paid routes; Python standard library only. Tests cover normal, empty/edge and failure input; synthetic inputs only.

Commands:

```sh
python3 skills/toofan/xlsx_cached_errors.py --test
python3 skills/toofan/pdf_form_boxes.py --test
```

Validation: [Skill selftests run 52453701369](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52453701369), workflow skill-selftests.yml, conclusion success, tested commit [19317169f6223b779308fb15b7a4ac06f91ea8c4](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/19317169f6223b779308fb15b7a4ac06f91ea8c4). Tests ran in GitHub Actions, not locally.

Duplicate review: compared BATCHES.md batches 1–7 and Toofan inventory, plus Signal Desk SKILLS.md/SKILLS-2.md and repository tree at 630783235053d6464c77212ba0df4827c944b057. Existing CSV formula-prefix audit is not XLSX cached-cell error inspection; HTML form inventory is not geometric PDF form-box validation. No matching document tools found in those inventories; no Signal Desk code copied.

Scope: only skills/toofan changed; shared README, workflows, TEAM and other member folders untouched. Two small document subskills, not full upstream document suites. Optional docx/pptx not collected.


## Post-v1.0.0 round — KHABAR / TALASH / WATCH companions (2026-12-31)

Scope: only this folder changes. The core implementations in skills/vazir/khabar,
skills/vazir/talash and skills/vazir/watch are deliberately NOT edited: they are
outside this round's allowed paths. These are explicit offline post-processors,
not new core versions, router registrations or automatic network integrations.
TEAM.md, shared indexes, workflow and all other members' files stay untouched.

### Duplicate review and useful differences

Reviewed the three core Python implementations and their README guides on main,
this folder's complete inventory/batches and the studio SKILLS.md gallery.
KHABAR already parses RSS/Atom, caches, merges feeds, filters keywords and selects
top headlines. TALASH already searches/fetches, ranks content, caches, highlights
snippets and searches history. WATCH already polls, filters typed/timed history
and exports CSV. None of those operations is reimplemented here.

- [khabar_source_balance.py](khabar_source_balance.py): article-host concentration
  across a saved KHABAR result. Reports unique exact-link counts by hostname,
  dominant host share, duplicates and unknown links separately. Unlike
  source_dedupe, the goal is concentration visibility, not cleaned URLs. Hostnames
  do NOT establish editorial ownership, corroboration or truth; subdomains stay
  separate. Missing/relative/credentialed/invalid links are unknown, excluded from
  the share denominator. A zero denominator yields null, not a misleading zero.
- [talash_rank_fusion.py](talash_rank_fusion.py): reciprocal-rank fusion (k=60) of
  separately supplied ranked provider results. Keeps every provider/rank
  contribution, uses at most one vote per exact URL per provider, stable URL
  tie-breaking and rejects repeated provider labels and explicitly failed
  results. Unlike TALASH content relevance ranking, this combines rankings, not
  page text. It does not fetch, rerun queries, canonicalize URLs or verify facts.
  Duplicate rows consume original ranks but never add votes. Exact URL variants
  remain separate; caller must supply comparable searches and distinct providers.
- [watch_recreation_audit.py](watch_recreation_audit.py): pairs same-root/path
  delete-to-add events within an explicit inclusive time window (default 5s).
  Useful for spotting rapid recreation/atomic-save churn without firing hooks.
  Aware ISO timestamps normalize to UTC, out-of-order history sorts stably;
  tied times retain input order. Each add consumes the latest pending delete.
  Root isolation prevents unrelated watches being paired. Missing legacy
  timestamps are counted as skipped; malformed/naive timestamps fail. No polling,
  filesystem access, shell execution, move inference or mutation of WATCH state.

### Commands and input contracts

All three: stdlib only, side-effect-free import, JSON stdin/stdout, invalid input
exits 2; synthetic deterministic selftest() via --test. Trusted-size saved input
only; raw JSON and results can contain private URLs/paths: do not commit them.

```sh
python3 skills/toofan/khabar_source_balance.py --test
python3 skills/toofan/talash_rank_fusion.py --test
python3 skills/toofan/watch_recreation_audit.py --test
python3 skills/toofan/khabar_source_balance.py < saved-khabar.json
python3 skills/toofan/talash_rank_fusion.py < saved-searches.json
python3 skills/toofan/watch_recreation_audit.py < saved-history-envelope.json
```

KHABAR: pass its read()/read_many() object directly, e.g.
{"headlines":[{"link":"https://news.example/article"}]}.
TALASH: list of provider-labelled saved search objects, e.g.
[{"provider":"wikipedia","ok":true,"results":[{"url":"https://en.wikipedia.org/wiki/Water"}]}].
The caller adds the provider label; it is not inferred. Include other provider
objects in that same list to fuse rankings. No hidden network calls.
WATCH: wrap Watcher.history() output as
{"window_seconds":5,"history":[{"path":"/root","timestamp":"2026-12-31T12:00:00Z","events":[{"type":"delete","path":"/root/a"}]}]}.
An add event for that same root/path within the window yields a recreation pair;
a delete alone yields none. This is a history audit, not a live watcher.

Tests cover KHABAR normal concentration, exact duplicates, unknown/malformed
links, empty results and invalid shapes; TALASH score/provenance, provider-order
invariance, duplicate-vote prevention, deterministic ties and invalid/failed
providers; WATCH inclusive/zero windows, timezone offsets, out-of-order records,
root isolation, consumed deletes, missing legacy timestamps and invalid inputs.

### Verified post-push gate

All three new --test entry points individually PASS in Skill selftests #769,
run 52966421489, source commit 9e94b3597b194c264967010b57a41dc7ef632651.
Workflow status Success, 57s. Existing KHABAR, TALASH and WATCH selftests also
PASS in that run; no failing skill rows shown. Tests executed in GitHub Actions,
not locally. Evidence: https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52966421489
This documentation-only follow-up must also be checked at its own push before
claiming the round complete; it does not change the tested Python source.


## Next-level round — chronology, rank drift and burst sessions (2026-12-31)

Scope: only skills/toofan changes in this round. Core KHABAR/TALASH/WATCH APIs,
router, shared catalog, workflows and other members' files remain unchanged.
These explicit offline companions complement the existing source-balance,
rank-fusion and recreation-audit companions; they do not replace them.

### Duplicate review

Read all three current core implementations and README guides, the existing
three companion sources, this BATCHES file and Toofan inventory; checked studio
SKILLS.md, skills/INDEX.md and current member-folder inventories. Core KHABAR
already parses, caches, merges, filters and selects headlines; TALASH already
fetches, ranks, highlights and retains search history; WATCH polls, filters
history and exports CSV. None is reimplemented. Related generic record_diff,
interval_coalesce/interval_merge and freshness_check tools are not rebranded:
these new contracts audit publication adjacency, compare same-query top-k ranks,
and sessionize timestamped file events by consecutive gaps, respectively.
No matching specialized feature appeared in the reviewed inventories/sources;
this is a scoped repository review, not a claim of worldwide novelty.

### New companions and limits

- khabar_chronology.py: aware ISO/RFC publication datelines against an explicit
  observed_at; reports one-based missing, invalid and future positions,
  newest-first adjacent order breaks and publication span. Missing/invalid
  dates break adjacency, equal dates are allowed; future means strictly after
  observation. Unlike freshness_check this audits an edition's ordering and
  uncertainty, not per-source age thresholds. It never reorders headlines or
  claims that publication date proves freshness/truth.
- talash_rank_drift.py: before/after top-k URL ranks for exactly the same explicit
  query and provider; entrants, exits, positive-climbed rank deltas and Jaccard
  overlap. Both-empty overlap is null. Failed snapshots, duplicate exact URLs,
  malformed URLs and mismatched identity are rejected. Different URL spellings
  stay distinct; caller must supply comparable saved searches. Unlike rank
  fusion it compares time snapshots, not provider votes. Not quality scoring.
- watch_burst_sessions.py: stable UTC event ordering within each exact root;
  consecutive gaps <= gap_seconds form sessions, with start/end/duration,
  event-type counts and distinct-path counts. Chaining may exceed the gap in
  total duration. Equal-time events and duplicate supplied events count as-is.
  Empty records make no sessions; missing legacy timestamps are validated then
  skipped/counted. Unlike recreation audit no delete/add pairing is attempted;
  unlike interval merging this starts with point events, not supplied intervals.
  No live debounce, hooks, filesystem access, moves or state mutation.

All three use Python stdlib only, side-effect-free imports, JSON stdin/stdout,
selftest() and --test. Invalid envelope input exits 2; unparseable individual
KHABAR publication dates are reported as unknown instead of invented. Inputs
are held in memory: trusted-size saved data only. Headline/results limits are
10,000; WATCH caps 10,000 records and 100,000 events including legacy events.
URLs and paths in input/output may be private: never commit actual account data.

### Commands and input examples

Run each selftest (no network, synthetic fixtures):

```sh
python3 skills/toofan/khabar_chronology.py --test
python3 skills/toofan/talash_rank_drift.py --test
python3 skills/toofan/watch_burst_sessions.py --test
```

For normal CLI usage omit --test and pipe a saved JSON envelope to stdin:

```json
{"observed_at":"2026-12-31T12:00:00Z","headlines":[{"published":"Thu, 31 Dec 2026 11:00:00 +0000"}]}
```

The KHABAR envelope adds observed_at to the saved read/read_many headline list.
For TALASH wrap each SearchClient result with the caller's query/provider:

```json
{"k":2,"before":{"query":"water","provider":"wikipedia","results":[{"url":"https://example.test/a"}]},"after":{"query":"water","provider":"wikipedia","results":[{"url":"https://example.test/b"}]}}
```

For WATCH wrap Watcher.history() in history (default gap_seconds is 5):

```json
{"gap_seconds":5,"history":[{"path":"/demo","timestamp":"2026-12-31T12:00:00Z","events":[{"type":"change","path":"/demo/a"}]}]}
```

Tests cover normal/empty/error inputs plus ISO/RFC offsets, future/equal dates,
unknown adjacency, top-k truncation, movement/overlap, failed or incomparable
snapshots, inclusive/zero gaps, chaining, out-of-order input, root isolation and
legacy timestamps. Existing Skill selftests workflow automatically discovers
these Python files and invokes each with --test; no workflow edits needed.

### Gate record

Code commits: 1111e74 (KHABAR), 3e9e86e (TALASH), 0cd6b79 (WATCH).
Post-push gate for the complete three-file source is Skill selftests #795:
https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52982665682
Final status and individual results must be verified in Actions, including the
push of this documentation; local Python execution is not claimed.


## Next-level round — brief coverage, excerpt budgets and lifecycle consistency (2026-12-31)

Scope: three new explicit offline companions in skills/toofan; existing
skills/vazir KHABAR, TALASH and WATCH APIs remain unchanged. No workflow,
router, shared index or other member code changed.

### Duplicate review and purpose

Reviewed current KHABAR/TALASH/WATCH source, Toofan inventory and batch notes,
other member inventories, and related field_coverage, section_budget and
transition_audit implementations. Earlier chronology/source-balance, rank
fusion/drift, burst sessions and recreation companions are not duplicated.
Novelty here is scoped to the reviewed repository, not a worldwide claim.

- [khabar_keyword_coverage.py](khabar_keyword_coverage.py): keyword brief to
  headline-position matrix, uncovered keywords, unmatched headlines and unknown
  titles. Unlike KHABAR's any-keyword filter, retains every requested term and
  reports coverage gaps instead of dropping nonmatching rows. Unlike generic
  field coverage, matches normalized title text, not object-key presence.
  NFKC + casefold substring matching (rain matches train); not semantic topic
  relevance, news completeness, truth or balanced editorial coverage. Missing,
  null and blank titles are unknown, not evidence of a negative match.
- [talash_excerpt_budget.py](talash_excerpt_budget.py): greedy whole-excerpt
  packing from saved multi_source_summary sentences, round-robin by exact
  citation's first appearance. The hard character budget includes citation
  strings, brackets, newlines and separators. Oversize items are skipped,
  never truncated; duplicate exact text/citation pairs count once. Original
  one-based positions and omission reasons survive. Unlike section_budget,
  this selects and renders cited excerpts under one total bound, not per-section
  word counts. Unlike fusion, no result ranks or provider votes are combined.
  Unicode codepoints, NOT tokens/bytes; not optimal packing, semantic synthesis,
  URL safety, source verification or proof of source independence. Per-source
  order is retained; selection order can differ from original sentence order.
- [watch_lifecycle_audit.py](watch_lifecycle_audit.py): infer present/absent state
  per exact root/path from supplied add/change/delete histories. Flags add while
  present and change/delete while absent, with record/event positions. Optional
  initial states allow snapshot-aware checking. Unknown initial state is NOT
  absence: a first change/delete can be legitimate. Every event resynchronizes
  inference, even anomalies. Unlike generic transition_audit, consumes WATCH
  history envelopes and tracks interleaved independent root/path states with
  optional initial observations, not adjacent labels plus caller-supplied edges.
  Unlike recreation audit, no timed delete/add pairing. Supplied event order is
  authoritative; timestamps are not sorted/interpreted. No filesystem access,
  polling, hooks, path canonicalization, move inference or WATCH-state mutation.
  Inconsistency is an audit signal, not proof of a missing event.

### Commands and input contracts

All three: stdlib only, side-effect-free imports, run(data), selftest(), --test,
JSON stdin/stdout, invalid input exits 2, no network or disk writes. Use trusted-
size saved JSON only; private titles, URLs, paths and excerpts can appear in
output and must not be committed. Core outputs are explicitly wrapped, not
silently fetched. Existing core commands remain backward compatible.

~~~sh
python3 skills/toofan/khabar_keyword_coverage.py --test
python3 skills/toofan/talash_excerpt_budget.py --test
python3 skills/toofan/watch_lifecycle_audit.py --test
python3 skills/toofan/khabar_keyword_coverage.py < edition.json
python3 skills/toofan/talash_excerpt_budget.py < excerpt-envelope.json
python3 skills/toofan/watch_lifecycle_audit.py < history-envelope.json
~~~

KHABAR: add keywords to an object containing its unchanged headlines list:
~~~json
{"keywords":["water","wind"],"headlines":[{"title":"Water update"},{}]}
~~~
TALASH: wrap a successful multi_source_summary result in summary:
~~~json
{"budget":80,"summary":{"ok":true,"sentences":[{"text":"Water flows.","citation":"https://example.org/water"}]}}
~~~
WATCH: wrap Watcher.history() in history, already in chronological input order:
~~~json
{"initial":[{"root":"/demo","path":"/demo/a","present":false}],"history":[{"path":"/demo","events":[{"type":"change","path":"/demo/a"}]}]}
~~~

Limits: KHABAR 1..100 normalized-unique keywords (200 characters each), 10000
headlines, 10000 characters per known title; TALASH 0..1000000 budget, 10000
sentences, 10000 characters/text, 4000/citation, successful summary required,
HTTP(S) citations without credentials/whitespace; WATCH 10000 records, 100000
events and initial states, 4000 characters/root or path, unique initial pairs.
WATCH legacy records without events need explicit caller conversion; nothing
is silently guessed from added/deleted arrays. None streams input JSON.

### Tests and post-push gate

Selftests cover normal, messy, empty and invalid inputs; Unicode normalization
and unknown titles; citation overhead at exact/under boundaries, zero budgets,
round-robin provenance, duplicate/oversize omission; unknown/explicit initial
state, root isolation, resynchronization and anomaly positions. Invalid shapes,
boolean numeric limits, malformed citations and duplicate initial pairs are
rejected. GitHub Actions discovers each new .py and invokes --test separately.

Code commits:
- fbbcae8bc1d58a0dcb71d358cb68fbf005b07332 — KHABAR coverage.
- 8ef6f2c9f069c977ebacf12c2d1f19d8c76aa806 — TALASH excerpt packing.
- acd3ac8416f6a8ccc2c60586b7fa722f92c40c8c — WATCH lifecycle audit.

Observed first two code pushes: Skill selftests #820 Success (1m 5s),
https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52988273049
and #822 Success (58s),
https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52988419738 .
This documentation push is not itself proof of the final gate: after it lands,
inspect its Actions summary for all three companion rows AND the original
KHABAR/TALASH/WATCH --test rows. Report unrelated failures separately; do not
block this round on them. No local Python execution is claimed.

All three companion --test rows and original KHABAR/TALASH/WATCH rows
individually PASS in code-complete run #823, Status Success, 1m 10s:
https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52988555430
Source acd3ac8416f6a8ccc2c60586b7fa722f92c40c8c. No FAIL table rows observed.
The final documentation-only push still requires its own post-push check.
