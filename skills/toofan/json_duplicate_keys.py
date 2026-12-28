"""Detect repeated object member names in saved JSON without returning values.
Usage: python3 skills/toofan/json_duplicate_keys.py < saved.txt
       python3 skills/toofan/json_duplicate_keys.py --test
Input: UTF-8 saved text on stdin. Output: one JSON object on stdout.
Failure: invalid input produces {"error": "invalid input"} and exit status 2.
Network: none; Python standard library only. Imports perform no I/O.
Limits: Reports duplicate occurrences in parser traversal order, not JSON paths; names may be sensitive. Trusted-size inputs only; input is held in memory.
"""
import json
import sys

def inspect(text):
    duplicates = []
    def pairs_hook(pairs):
        seen = set()
        for key, value in pairs:
            if key in seen:
                duplicates.append(key)
            seen.add(key)
        return dict(pairs)
    def reject_constant(value):
        raise ValueError("nonstandard number")
    json.loads(text, object_pairs_hook=pairs_hook, parse_constant=reject_constant)
    return {"duplicate_keys": duplicates, "count": len(duplicates)}


def selftest():
    # Normal: unique keys in separate objects are not duplicates.
    assert inspect('{"a":1,"b":{"a":2}}')["count"] == 0
    # Messy: repeated escaped keys and nested duplicates.
    assert inspect(' {"x":{"a":1,"a":2}, "x":3} ')["duplicate_keys"] == ["a", "x"]
    # Incomplete/failure: malformed JSON must be rejected.
    try:
        inspect('{"a":')
    except ValueError:
        pass
    else:
        raise AssertionError("accepted truncated JSON")
    print("PASS json_duplicate_keys: normal, messy, incomplete")

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError("arguments")
            print(json.dumps(inspect(sys.stdin.read()), ensure_ascii=True))
        except (ValueError, TypeError, RecursionError):
            print(json.dumps({"error": "invalid input"}))
            sys.exit(2)
          
