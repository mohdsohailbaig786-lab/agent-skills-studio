"""Group adjacent equal strings into ordered [value, count] runs (not compression).
Usage: python3 skills/parwaaz/run_length.py '{"items":["a","a","b"]}'
Input: JSON object with items, a list of at most 10000 strings. Output: JSON runs.
Empty input list returns []; whitespace and empty strings are preserved exactly.
Missing/wrong input raises ValueError; CLI errors exit 2. Standard library, offline;
no network, files, dependencies or import-time effects. Self-test: --test.
"""
def solve(data):
    items = data.get("items")
    if not isinstance(items, list) or len(items) > 10000 or any(not isinstance(x, str) for x in items):
        raise ValueError("items must be at most 10000 strings")
    out = []
    for item in items:
        if out and out[-1][0] == item:
            out[-1][1] += 1
        else:
            out.append([item, 1])
    return out


def selftest():
    assert solve({"items": ["a", "a", "b", "a"]}) == [["a", 2], ["b", 1], ["a", 1]]  # normal
    assert solve({"items": ["", "", " a ", "a"]}) == [["", 2], [" a ", 1], ["a", 1]] and solve({"items": []}) == []  # messy
    for bad in ({}, {"items": ["a", None]}, {"items": "aaa"}):  # adhura
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")


if __name__ == "__main__":
    import json
    import sys
    if sys.argv[1:] == ["--test"]:
        selftest()
        print("PASS: normal, messy, adhura")
    else:
        try:
            if len(sys.argv) != 2:
                raise ValueError("expected one JSON object or --test")
            data = json.loads(sys.argv[1])
            if not isinstance(data, dict):
                raise ValueError("expected JSON object")
            print(json.dumps(solve(data), allow_nan=False))
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            print("error: " + str(exc), file=sys.stderr)
            sys.exit(2)
          
