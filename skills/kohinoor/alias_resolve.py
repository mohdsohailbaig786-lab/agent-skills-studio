"""Resolve an explicit alias chain to a canonical label; reject ambiguous maps and cycles.

Usage: python3 skills/kohinoor/alias_resolve.py < input.json
       python3 skills/kohinoor/alias_resolve.py --test
Input: object with aliases (string-to-string object) and label (nonempty string).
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
    return value.strip().casefold()

def transform(data):
    if not isinstance(data, dict) or not isinstance(data.get("aliases"), dict):
        raise ValueError("aliases object required")
    aliases = {}
    for key, value in data["aliases"].items():
        key, value = clean(key), clean(value)
        if key in aliases:
            raise ValueError("normalized alias collision")
        aliases[key] = value
    current = clean(data["label"])
    chain = [current]
    seen = set()
    while current in aliases:
        if current in seen:
            raise ValueError("alias cycle")
        seen.add(current)
        current = aliases[current]
        chain.append(current)
    return {"canonical": current, "chain": chain}


def selftest():
    assert transform({"aliases": {"a": "b", "b": "c"}, "label": "a"}) == {"canonical": "c", "chain": ["a", "b", "c"]}
    assert transform({"aliases": {"  OLD ": " New "}, "label": " Old "})["canonical"] == "new"
    try:
        transform({"aliases": {}})
    except KeyError:
        pass
    else:
        raise AssertionError("missing label accepted")
    try:
        transform({"aliases": {"a": "a"}, "label": "a"})
    except ValueError:
        pass
    else:
        raise AssertionError("cycle accepted")
    print("PASS: alias_resolve (normal, messy, incomplete)")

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
          
