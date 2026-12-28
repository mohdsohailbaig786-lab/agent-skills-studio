"""Stable sort records by one explicit string field for an organized view.

Usage: python3 skills/kohinoor/record_sort.py < input.json
Example input: {"records":[{"title":"B"},{"title":"A"}],"field":"title"}
Input: one JSON object on stdin, with fields shown above.
Output: one JSON object on stdout. --test runs deterministic offline selftests.
Failure: invalid/incomplete input writes a diagnostic to stderr and exits 2.
Network: none. Standard library only; no file writes or import-time operations.
Limits: Case-sensitive Python string order; no fuzzy rank, type coercion or persistent changes.
"""

import json
import sys


def run(data):
    records, field = data.get("records"), data.get("field")
    if not isinstance(records, list) or not isinstance(field, str) or not field.strip():
        raise ValueError("records list and nonblank field required")
    if any(not isinstance(r, dict) or not isinstance(r.get(field), str) for r in records):
        raise ValueError("each record must contain the string sort field")
    return {"records": sorted(records, key=lambda r: r[field])}


def rejects(value):
    try:
        run(value)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def selftest():
    # Normal, messy and incomplete inputs; also empty and invalid cases.
    assert run({"records": [{"k": "b"}, {"k": "a"}], "field": "k"}) == {"records": [{"k": "a"}, {"k": "b"}]}
    messy = {"records": [{"k": "x", "i": 1}, {"k": " x"}, {"k": "x", "i": 2}], "field": "k"}
    assert run(messy)["records"] == [messy["records"][1], messy["records"][0], messy["records"][2]]
    assert run({"records": [], "field": "k"}) == {"records": []}
    for bad in ({}, {"records": [{}], "field": "k"}, {"records": [{"k": None}], "field": "k"}):
        rejects(bad)
    print("PASS record_sort")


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
    
