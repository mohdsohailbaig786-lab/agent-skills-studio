# heading_hierarchy_repair

## Instructions
Audit Markdown heading levels for logical nesting while preserving exact heading text, order, body text, links and code fences. Use a supplied document outline when available. Do not infer section ownership from level numbers alone: flag ambiguous parents. Repair a skipped level only when surrounding content establishes its parent. Return Revised Markdown and Hierarchy decisions. This is structure editing, not new heading generation.

## Example check
Input: "# Guide
## Setup
Setup steps follow.
#### Windows
Windows-specific setup." Expected: Windows becomes "### Windows" under Setup, with all other text unchanged. PASS if only its heading marker changes; FAIL if the title or body is rewritten. Edge: a # inside a fenced code block remains untouched; ambiguous parentage is flagged.

Manual example checks only; no executable --test interface or independent automated validation is claimed.
