"""Inventory rule kinds in saved gitignore text without touching the filesystem.
Usage: python3 skills/toofan/gitignore_rules.py < input.txt
       python3 skills/toofan/gitignore_rules.py --test
Input: trusted-size UTF-8 text on stdin; output: one JSON object.
Failures: invalid input returns JSON error and exit 1; unknown CLI flags exit nonzero.
Network: none; standard library only, imports have no side effects.
Limits: Counts syntax only, never decides whether any path is ignored; no Git wildmatch or parent inheritance.
"""

import json
import csv


def inspect(text):
    result = dict(rules=0, comments=0, negated=0, directory_only=0, anchored=0)
    for raw in text.splitlines():
        line = raw.rstrip(" ")
        if not line:
            continue
        if line.startswith("#"):
            result["comments"] += 1
            continue
        result["rules"] += 1
        if line.startswith("!"):
            result["negated"] += 1
            line = line[1:]
        result["directory_only"] += int(line.endswith("/"))
        result["anchored"] += int(line.startswith("/"))
    return result


def selftest():
    # Normal.
    assert inspect("*.pyc\n/build/\n!keep.txt") == dict(rules=3, comments=0, negated=1, directory_only=1, anchored=1)
    # Messy: escaped comment/negation, CRLF and blank lines.
    assert inspect("# note\r\n\\#literal\r\n\\!literal\r\n!/cache/  \r\n\r\n") == dict(rules=3, comments=1, negated=1, directory_only=1, anchored=1)
    # Incomplete/empty input.
    assert inspect("") == dict(rules=0, comments=0, negated=0, directory_only=0, anchored=0)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--test"]:
        selftest()
        print("PASS")
    elif sys.argv[1:]:
        raise SystemExit("Use --test or provide UTF-8 text on stdin")
    else:
        try:
            print(json.dumps(inspect(sys.stdin.read()), ensure_ascii=True))
        except (ValueError, TypeError, csv.Error) as exc:
            print(json.dumps({"error": "invalid input"}))
            raise SystemExit(1)
