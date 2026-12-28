"""Aggregate explicit record tags into an inverted label index; do not infer tags from prose.

Usage: python3 skills/kohinoor/tag_rollup.py < input.json
       python3 skills/kohinoor/tag_rollup.py --test
Input: object with records [{id (unique nonempty string), tags (list of nonempty strings)}].
Output: JSON on stdout; errors on stderr with exit 2. Invalid/missing fields
are rejected; inputs are never changed. Standard library only, fully offline;
no network, persistence, clock access or import-time actions. See BATCHES.md
for scope limitations. --test runs normal, messy and incomplete cases.
"""
import json
import sys

def clean(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("nonempty string required")
    return value.strip()

def transform(data):
    if not isinstance(data, dict) or not isinstance(data.get("records"), list):
        raise ValueError("records list required")
    index, ids, untagged = {}, set(), []
    for row in data["records"]:
        if not isinstance(row, dict) or not isinstance(row.get("tags"), list):
            raise ValueError("record tags list required")
        key = clean(row["id"])
        if key in ids:
            raise ValueError("duplicate record id")
        ids.add(key)
        tags = sorted({clean(tag).casefold() for tag in row["tags"]})
        if not tags:
            untagged.append(key)
        for tag in tags:
            index.setdefault(tag, []).append(key)
    return {"tags": {tag: {"count": len(keys), "ids": keys} for tag, keys in sorted(index.items())}, "untagged": untagged}


def selftest():
    assert transform({"records": [{"id": "a", "tags": ["work"]}, {"id": "b", "tags": ["work"]}]}) == {"tags": {"work": {"count": 2, "ids": ["a", "b"]}}, "untagged": []}
    assert transform({"records": [{"id": " a ", "tags": [" WORK ", "work"]}, {"id": "b", "tags": []}]}) == {"tags": {"work": {"count": 1, "ids": ["a"]}}, "untagged": ["b"]}
    try:
        transform({"records": [{"id": "a"}]})
    except ValueError:
        pass
    else:
        raise AssertionError("missing tags accepted")
    print("PASS: tag_rollup (normal, messy, incomplete)")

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
          
