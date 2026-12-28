"""Import a supplied CSV text inventory into exact-header JSON records without touching files.

Usage: python3 skills/kohinoor/csv_records.py < input.json
Example input: {"text":"id,note\na,hello\n"}
Input: one JSON object on stdin, with fields shown above.
Output: one JSON object on stdout. --test runs deterministic offline selftests.
Failure: invalid/incomplete input writes a diagnostic to stderr and exits 2.
Network: none. Standard library only; no file writes or import-time operations.
Limits: Comma delimiter and standard CSV quoting only; header whitespace is trimmed, values preserved. Duplicate/blank headers and ragged rows rejected; blank physical rows ignored. No type inference or spreadsheet formula execution.
"""

import json
import sys
import csv
import io


def run(data):
    text = data.get("text")
    if not isinstance(text, str):
        raise ValueError("CSV text required")
    try:
        rows = [r for r in csv.reader(io.StringIO(text, newline=""), strict=True) if r]
    except csv.Error as exc:
        raise ValueError("invalid CSV quoting") from exc
    if not rows:
        raise ValueError("CSV header required")
    headers = [h.strip() for h in rows[0]]
    if any(not h for h in headers) or len(set(headers)) != len(headers):
        raise ValueError("headers must be nonblank and unique after trimming")
    if any(len(r) != len(headers) for r in rows[1:]):
        raise ValueError("row width differs from header")
    return {"headers": headers, "records": [dict(zip(headers, r)) for r in rows[1:]]}


def rejects(value):
    try:
        run(value)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def selftest():
    # Normal, messy and incomplete inputs; also empty and invalid cases.
    assert run({"text": "id,note\na,hello\n"}) == {"headers": ["id", "note"], "records": [{"id": "a", "note": "hello"}]}
    assert run({"text": ' id ,note\r\na,"x,y"\r\n\r\nb,"two\nlines"'})["records"] == [{"id": "a", "note": "x,y"}, {"id": "b", "note": "two\nlines"}]
    assert run({"text": "id"})["records"] == []
    for bad in ({}, {"text": ""}, {"text": "a,b\n1"}, {"text": "a, a"}, {"text": 'a\n"unterminated'}):
        rejects(bad)
    print("PASS csv_records")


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
  
