"""Reflow a supplied plain-text note into bounded-width lines for display.

Usage: python3 skills/kohinoor/note_reflow.py < input.json
Example input: {"text":"one two three","width":7}
Input: one JSON object on stdin, with fields shown above.
Output: one JSON object on stdout. --test runs deterministic offline selftests.
Failure: invalid/incomplete input writes a diagnostic to stderr and exits 2.
Network: none. Standard library only; no file writes or import-time operations.
Limits: Normalizes whitespace inside blank-line-separated paragraphs; not Markdown-aware. Width counts Unicode code points, not terminal columns. Long words are split.
"""

import json
import sys
import re
import textwrap


def run(data):
    text, width = data.get("text"), data.get("width")
    if not isinstance(text, str) or type(width) is not int or not 1 <= width <= 1000:
        raise ValueError("text string and integer width 1..1000 required")
    paragraphs = re.split(r"\n[ \t]*\n", text.replace("\r\n", "\n").replace("\r", "\n"))
    normalized = [" ".join(p.split()) for p in paragraphs if p.strip()]
    wrapped = ["\n".join(textwrap.wrap(p, width=width, break_long_words=True, break_on_hyphens=False)) for p in normalized]
    return {"text": "\n\n".join(wrapped)}


def rejects(value):
    try:
        run(value)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def selftest():
    # Normal, messy and incomplete inputs; also empty and invalid cases.
    assert run({"text": "one two three", "width": 7}) == {"text": "one two\nthree"}
    assert run({"text": "  one\t two\r\n\r\n abcdef  ", "width": 4}) == {"text": "one\ntwo\n\nabcd\nef"}
    assert run({"text": " \n", "width": 1}) == {"text": ""}
    for bad in ({"text": "a"}, {"text": None, "width": 5}, {"text": "a", "width": True}, {"text": "a", "width": 0}):
        rejects(bad)
    print("PASS note_reflow")


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    try:
        if sys.argv[1:]:
            raise ValueError("only --test or JSON stdin supported")
        data = json.load(sys.stdin)
        if not isinstance(data, dict):
            raise ValueError("top-level JSON object required")
        print(json.dumps(run(data), ensure_ascii=False))
        return 0
    except (ValueError, RecursionError) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
  
