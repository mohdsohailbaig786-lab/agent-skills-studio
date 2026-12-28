"""Locate malformed percent-escape starts in saved URI or form-encoded text.
Usage: python3 skills/toofan/percent_escape_audit.py < input.txt
       python3 skills/toofan/percent_escape_audit.py --test
Input: trusted-size UTF-8 text on stdin; output: one JSON object.
Failures: invalid input returns JSON error and exit 1; unknown CLI flags exit nonzero.
Network: none; standard library only, imports have no side effects.
Limits: Reports zero-based Unicode character offsets, not byte offsets; no decoding, URL validation or safety guarantee.
"""

import json
import csv
import string


def inspect(text):
    valid = 0
    invalid = []
    for index, char in enumerate(text):
        if char != "%":
            continue
        pair = text[index + 1:index + 3]
        if len(pair) == 2 and all(c in string.hexdigits for c in pair):
            valid += 1
        else:
            invalid.append(index)
    return {"valid_escapes": valid, "invalid_offsets": invalid}


def selftest():
    # Normal.
    assert inspect("a%20b%2F") == {"valid_escapes": 2, "invalid_offsets": []}
    # Messy: Unicode offsets, adjacent percent signs, mixed-case hex.
    assert inspect("é%%aF%GG") == {"valid_escapes": 1, "invalid_offsets": [1, 5]}
    # Incomplete escape.
    assert inspect("x%2") == {"valid_escapes": 0, "invalid_offsets": [1]}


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
