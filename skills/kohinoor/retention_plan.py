"""Classify explicit record expiry dates into a non-destructive retention review plan.

Usage: python3 skills/kohinoor/retention_plan.py < input.json
       python3 skills/kohinoor/retention_plan.py --test
Input: object with as_of (ISO date) and records [{id, expires (ISO date or null)}].
Output: JSON on stdout; errors on stderr with exit 2. Invalid/missing fields
are rejected; inputs are never changed. Standard library only, fully offline;
no network, persistence, clock access or import-time actions. See BATCHES.md
for scope limitations. --test runs normal, messy and incomplete cases.
"""
import json
import sys

from datetime import date

def day(value):
    if not isinstance(value, str) or len(value) != 10:
        raise ValueError("date must be YYYY-MM-DD")
    return date.fromisoformat(value)

def transform(data):
    if not isinstance(data, dict) or not isinstance(data.get("records"), list):
        raise ValueError("records list required")
    as_of = day(data["as_of"])
    result = {"review": [], "keep": [], "unspecified": []}
    ids = set()
    for row in data["records"]:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip():
            raise ValueError("nonempty record id required")
        key = row["id"].strip()
        if key in ids:
            raise ValueError("duplicate id")
        ids.add(key)
        expiry = row["expires"]
        bucket = "unspecified" if expiry is None else ("review" if day(expiry) <= as_of else "keep")
        result[bucket].append(key)
    return result


def selftest():
    assert transform({"as_of": "2026-12-28", "records": [{"id": "a", "expires": "2026-12-28"}, {"id": "b", "expires": "2027-01-01"}]}) == {"review": ["a"], "keep": ["b"], "unspecified": []}
    assert transform({"as_of": "2026-12-28", "records": [{"id": "  c  ", "expires": None}]})["unspecified"] == ["c"]
    try:
        transform({"as_of": "2026-12-28", "records": [{"id": "a"}]})
    except KeyError:
        pass
    else:
        raise AssertionError("missing expiry accepted")
    print("PASS: retention_plan (normal, messy, incomplete)")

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
