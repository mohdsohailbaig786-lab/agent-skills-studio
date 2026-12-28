"""Build a line-addressed ATX heading outline from supplied Markdown, ignoring fenced blocks.

Usage: python3 skills/kohinoor/markdown_sections.py < input.json
       python3 skills/kohinoor/markdown_sections.py --test
Input: object with text (string); supports # through ###### headings and backtick/tilde fences.
Output: JSON on stdout; errors on stderr with exit 2. Invalid/missing fields
are rejected; inputs are never changed. Standard library only, fully offline;
no network, persistence, clock access or import-time actions. See BATCHES.md
for scope limitations. --test runs normal, messy and incomplete cases.
"""
import json
import sys

import re

def transform(data):
    if not isinstance(data, dict) or not isinstance(data.get("text"), str):
        raise ValueError("text string required")
    result, stack = [], []
    fence = None
    for number, line in enumerate(data["text"].splitlines(), 1):
        mark = re.match(r"^ {0,3}([`]{3,}|[~]{3,})", line)
        if mark:
            token = mark.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and not line.strip().strip(chr(96) + "~").strip():
                fence = None
            continue
        if fence is not None:
            continue
        hit = re.match(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$", line)
        if hit:
            level = len(hit.group(1))
            title = re.sub(r"[ \t]+#+[ \t]*$", "", hit.group(2)).strip()
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, title))
            result.append({"line": number, "level": level, "title": title, "path": [x[1] for x in stack]})
    return result


def selftest():
    assert transform({"text": "# A\n## B"})[-1] == {"line": 2, "level": 2, "title": "B", "path": ["A", "B"]}
    assert transform({"text": "  # A ###\n~~~python\n# hidden\n~~~\n### C"})[-1]["path"] == ["A", "C"]
    try:
        transform({})
    except ValueError:
        pass
    else:
        raise AssertionError("missing text accepted")
    print("PASS: markdown_sections (normal, messy, incomplete)")

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError("expected JSON on stdin or --test")
            print(json.dumps(transform(json.load(sys.stdin)), ensure_ascii=False, sort_keys=True))
        except (ValueError, TypeError, KeyError) as exc:
            print("ERROR: " + str(exc), file=sys.stderr)
            sys.exit(2)
          
