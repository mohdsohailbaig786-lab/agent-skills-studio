"""Count hunk markers, added, removed and context lines in a saved unified diff.
Usage: python3 skills/toofan/unified_diff_stats.py < input.txt
       python3 skills/toofan/unified_diff_stats.py --test
Input: trusted-size UTF-8 text on stdin; output: one JSON object.
Failures: invalid input returns JSON error and exit 1; unknown CLI flags exit nonzero.
Network: none; standard library only, imports have no side effects.
Limits: Line scanner, not patch validation/application; headers and text outside hunks ignored.
"""

import json
import csv
import re


def inspect(text):
    result = dict(hunks=0, added=0, removed=0, context=0)
    active = False
    for line in text.splitlines():
        if line.startswith(("diff ", "--- ", "+++ ")):
            active = False
        elif re.match(r"^@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@", line):
            active = True
            result["hunks"] += 1
        elif active and line[:1] in ("+", "-", " "):
            result[{"+": "added", "-": "removed", " ": "context"}[line[0]]] += 1
    return result


def selftest():
    # Normal.
    assert inspect("--- a/x\n+++ b/x\n@@ -1 +1 @@\n-old\n+new\n") == dict(hunks=1, added=1, removed=1, context=0)
    # Messy: CRLF, multiple files, no-newline marker and outside text.
    r = inspect("noise\r\n@@ -1,2 +1,2 @@\r\n keep\r\n-a\r\n+b\r\n\\ No newline at end of file\r\ndiff --git a/y b/y\r\n+outside\r\n@@ -0,0 +1 @@\r\n+c")
    assert r == dict(hunks=2, added=2, removed=1, context=1)
    # Incomplete header must not invent a hunk.
    assert inspect("@@ -1 +\n+orphan") == dict(hunks=0, added=0, removed=0, context=0)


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
