"""Split supplied records by an explicit positional boolean mask, retaining source indices.

Usage: python3 skills/kohinoor/record_partition.py < input.json
Example input: {"records":["a","b"],"mask":[true,false]}
Input: one JSON object on stdin, with fields shown above.
Output: one JSON object on stdout. --test runs deterministic offline selftests.
Failure: invalid/incomplete input writes a diagnostic to stderr and exits 2.
Network: none. Standard library only; no file writes or import-time operations.
Limits: No predicate inference, task status interpretation or automatic approval; mask length must match.
"""

import json
import sys


def run(data):
    records, mask = data.get("records"), data.get("mask")
    if not isinstance(records, list) or not isinstance(mask, list):
        raise ValueError("records and mask lists required")
    if len(records) != len(mask) or any(type(v) is not bool for v in mask):
        raise ValueError("mask must contain exactly one boolean per record")
    result = {"selected": [], "remaining": []}
    for i, (record, selected) in enumerate(zip(records, mask)):
        result["selected" if selected else "remaining"].append({"index": i, "record": record})
    return result


def rejects(value):
    try:
        run(value)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def selftest():
    # Normal, messy and incomplete inputs; also empty and invalid cases.
    assert run({"records": ["a", "b"], "mask": [True, False]}) == {"selected": [{"index": 0, "record": "a"}], "remaining": [{"index": 1, "record": "b"}]}
    assert run({"records": [None, {}, " "], "mask": [False, True, True]})["selected"] == [{"index": 1, "record": {}}, {"index": 2, "record": " "}]
    assert run({"records": [], "mask": []}) == {"selected": [], "remaining": []}
    for bad in ({"records": []}, {"records": [1], "mask": []}, {"records": [1], "mask": [1]}):
        rejects(bad)
    print("PASS record_partition")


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
  
