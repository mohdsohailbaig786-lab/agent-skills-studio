"""Audit explicit Markdown checkboxes, retaining line numbers and flagging blank checkbox labels.

Usage: python3 skills/kohinoor/checklist_audit.py < input.json
       python3 skills/kohinoor/checklist_audit.py --test
Input: object with text (string); only unordered -/*/+ checkbox lines are recognized.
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
    result = {"done": [], "open": [], "blank": []}
    fence = None
    for number, line in enumerate(data["text"].splitlines(), 1):
        mark = re.match(r"^ {0,3}([~]{3,}|[`]{3,})", line)
        if mark:
            token = mark.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and not line.strip().strip(chr(96) + "~").strip():
                fence = None
            continue
        if fence is not None:
            continue
        hit = re.match(r"^\s*[-*+]\s+\[([ xX])\](?:[ \t]+(.*)|[ \t]*)$", line)
        if hit:
            label = (hit.group(2) or "").strip()
            bucket = "blank" if not label else ("done" if hit.group(1).lower() == "x" else "open")
            result[bucket].append({"line": number, "text": label})
    return result


def selftest():
    assert transform({"text": "- [x] sent\n- [ ] review"}) == {"done": [{"line": 1, "text": "sent"}], "open": [{"line": 2, "text": "review"}], "blank": []}
    result = transform({"text": " * [X]  Done  \n- [ ]   \n~~~\n- [x] hidden\n~~~"})
    assert result["done"] == [{"line": 1, "text": "Done"}] and result["blank"] == [{"line": 2, "text": ""}]
    try:
        transform({"text": None})
    except ValueError:
        pass
    else:
        raise AssertionError("incomplete text accepted")
    print("PASS: checklist_audit (normal, messy, incomplete)")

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
          
