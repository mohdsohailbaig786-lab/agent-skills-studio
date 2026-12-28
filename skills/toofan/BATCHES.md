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
