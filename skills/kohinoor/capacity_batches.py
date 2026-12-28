"""Group an ordered supplied inventory into consecutive capacity-bounded batches using explicit integer weights.

Usage: python3 skills/kohinoor/capacity_batches.py < input.json
Example input: {"items":[{"id":"a","weight":2},{"id":"b","weight":3}],"capacity":4}
Input: one JSON object on stdin, with fields shown above.
Output: one JSON object on stdout. --test runs deterministic offline selftests.
Failure: invalid/incomplete input writes a diagnostic to stderr and exits 2.
Network: none. Standard library only; no file writes or import-time operations.
Limits: Greedy next-fit only, not optimal packing or task scheduling. Preserves input order; rejects an item exceeding capacity. No inferred sizes, dates or file access.
"""

import json
import sys


def run(data):
    items, capacity = data.get("items"), data.get("capacity")
    if not isinstance(items, list) or type(capacity) is not int or capacity < 1:
        raise ValueError("items list and positive integer capacity required")
    ids = set()
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"].strip():
            raise ValueError("each item requires a nonblank string id")
        weight = item.get("weight")
        if item["id"] in ids or type(weight) is not int or not 0 <= weight <= capacity:
            raise ValueError("unique ids and integer weights 0..capacity required")
        ids.add(item["id"])
    batches = []
    for item in items:
        if not batches or batches[-1]["weight"] + item["weight"] > capacity:
            batches.append({"weight": 0, "items": []})
        batches[-1]["items"].append(item)
        batches[-1]["weight"] += item["weight"]
    return {"batches": batches}


def rejects(value):
    try:
        run(value)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def selftest():
    # Normal, messy and incomplete inputs; also empty and invalid cases.
    assert [b["weight"] for b in run({"items": [{"id": "a", "weight": 2}, {"id": "b", "weight": 3}], "capacity": 4})["batches"]] == [2, 3]
    messy = [{"id": " a", "weight": 0}, {"id": "a", "weight": 4}, {"id": "A", "weight": 0}]
    assert run({"items": messy, "capacity": 4}) == {"batches": [{"weight": 4, "items": messy}]}
    assert run({"items": [], "capacity": 1}) == {"batches": []}
    for bad in ({"items": []}, {"items": [{}], "capacity": 1}, {"items": [{"id": "a", "weight": 2}], "capacity": 1}, {"items": [], "capacity": True}, {"items": [{"id": "a", "weight": True}], "capacity": 1}):
        rejects(bad)
    print("PASS capacity_batches")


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
  
