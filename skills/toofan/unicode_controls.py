"""Locate invisible Unicode formatting and control codepoints, without echoing text.
Usage: python3 skills/toofan/unicode_controls.py < input.txt
Input: UTF-8 stdin. Output: JSON on stdout.
Failures: invalid input emits a generic JSON error and exits 2.
Network: none; standard library only. Self-check: --test.
Limit: input is processed in memory; saved text only, not live fetching.
"""
import sys
import json

import unicodedata

def inspect(text):
    findings = []
    line, column = 1, 1
    for offset, char in enumerate(text):
        category = unicodedata.category(char)
        if category in ('Cf', 'Cc') and char not in '\n\r\t':
            findings.append({'offset': offset, 'line': line, 'column': column, 'codepoint': f'U+{ord(char):04X}', 'category': category})
        if char == '\n':
            line, column = line + 1, 1
        else:
            column += 1
    return findings

def selftest():
    # normal case
    assert inspect("hello\nworld") == []
    # messy case
    assert inspect("a‮b\u0000") == [{'offset': 1, 'line': 1, 'column': 2, 'codepoint': 'U+202E', 'category': 'Cf'}, {'offset': 3, 'line': 1, 'column': 4, 'codepoint': 'U+0000', 'category': 'Cc'}]
    # incomplete case
    assert inspect("") == []
    print("PASS unicode_controls (normal, messy, incomplete)")

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            print(json.dumps(inspect(sys.stdin.read()), ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError):
            print(json.dumps({"error": "invalid or incomplete input"}))
            sys.exit(2)
