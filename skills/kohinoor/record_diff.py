"""Compare two supplied JSON record snapshots without applying a patch.

Usage: python3 skills/kohinoor/record_diff.py < input.json
       python3 skills/kohinoor/record_diff.py --test
Input: object with before and after objects; field names are compared exactly.
Output: JSON on stdout; errors on stderr with exit 2. Invalid/missing fields
are rejected; inputs are never changed. Standard library only, fully offline;
no network, persistence, clock access or import-time actions. See BATCHES.md
for scope limitations. --test runs normal, messy and incomplete cases.
"""
import json
import sys

def transform(data):
    if not isinstance(data, dict) or not all(isinstance(data.get(k), dict) for k in ("before", "after")):
        raise ValueError("before and after objects required")
    before, after = data["before"], data["after"]
    if not all(isinstance(k, str) for k in list(before) + list(after)):
        raise ValueError("string field names required")
    changed = []
    for key in sorted(before.keys() & after.keys()):
        if json.dumps(before[key], sort_keys=True) != json.dumps(after[key], sort_keys=True):
            changed.append({"field": key, "before": before[key], "after": after[key]})
    return {"added": {k: after[k] for k in sorted(after.keys() - before.keys())},
            "removed": {k: before[k] for k in sorted(before.keys() - after.keys())},
            "changed": changed}


def selftest():
    assert transform({"before": {"a": 1, "b": 2}, "after": {"a": 3, "c": 4}}) == {"added": {"c": 4}, "removed": {"b": 2}, "changed": [{"field": "a", "before": 1, "after": 3}]}
    assert transform({"before": {" a ": None, "n": True}, "after": {" a ": None, "n": 1}})["changed"] == [{"field": "n", "before": True, "after": 1}]
    try:
        transform({"before": {}})
    except ValueError:
        pass
    else:
        raise AssertionError("missing snapshot accepted")
    print("PASS: record_diff (normal, messy, incomplete)")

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
          
