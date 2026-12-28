"""Left-join two explicit record inventories by an exact string key, preserving both records.

Usage: python3 skills/kohinoor/record_join.py < input.json
Example input: {"left":[{"id":"a"}],"right":[{"id":"a","note":"x"}],"key":"id"}
Input: one JSON object on stdin, with fields shown above.
Output: one JSON object on stdout. --test runs deterministic offline selftests.
Failure: invalid/incomplete input writes a diagnostic to stderr and exits 2.
Network: none. Standard library only; no file writes or import-time operations.
Limits: Right keys must be unique; left duplicates allowed. Unmatched right is null; no merging, inference or database access.
"""

import json
import sys


def run(data):
    left, right, key = data.get("left"), data.get("right"), data.get("key")
    if not isinstance(left, list) or not isinstance(right, list) or not isinstance(key, str) or not key.strip():
        raise ValueError("left/right lists and nonblank key required")
    if any(not isinstance(r, dict) or not isinstance(r.get(key), str) or not r[key].strip() for r in left + right):
        raise ValueError("all records require a nonblank string key value")
    index = {}
    for r in right:
        if r[key] in index:
            raise ValueError("duplicate right key")
        index[r[key]] = r
    return {"rows": [{"left": r, "right": index.get(r[key])} for r in left]}


def rejects(value):
    try:
        run(value)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def selftest():
    # Normal, messy and incomplete inputs; also empty and invalid cases.
    assert run({"left": [{"id": "a"}], "right": [{"id": "a", "n": 2}], "key": "id"})["rows"] == [{"left": {"id": "a"}, "right": {"id": "a", "n": 2}}]
    assert run({"left": [{"id": " a"}, {"id": "A"}], "right": [{"id": "a"}], "key": "id"})["rows"] == [{"left": {"id": " a"}, "right": None}, {"left": {"id": "A"}, "right": None}]
    assert run({"left": [], "right": [], "key": "id"}) == {"rows": []}
    for bad in ({"left": []}, {"left": [{}], "right": [], "key": "id"}, {"left": [], "right": [{"id": "a"}, {"id": "a"}], "key": "id"}):
        rejects(bad)
    print("PASS record_join")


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
  
