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
