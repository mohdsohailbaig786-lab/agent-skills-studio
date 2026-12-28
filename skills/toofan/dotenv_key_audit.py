"""Audit dotenv key names and duplicate lines; never emit values.
Usage: python3 skills/toofan/dotenv_key_audit.py < input.txt
Input: UTF-8 stdin. Output: JSON on stdout.
Failures: invalid input emits a generic JSON error and exits 2.
Network: none; standard library only. Self-check: --test.
Limit: input is processed in memory; saved text only, not live fetching.
"""
import sys
import json

import re

def inspect(text):
    keys, duplicates, invalid = {}, [], []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('export '):
            line = line[7:].lstrip()
        key, sep, _ = line.partition('=')
        key = key.strip()
        if not sep or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key):
            invalid.append(number)
        elif key in keys:
            duplicates.append({'key': key, 'line': number, 'first_line': keys[key]})
        else:
            keys[key] = number
    return {'keys': sorted(keys), 'duplicates': duplicates, 'invalid_lines': invalid}

def selftest():
    # normal case
    assert inspect("A=one\nB=two") == {'keys': ['A', 'B'], 'duplicates': [], 'invalid_lines': []}
    # messy case
    assert inspect("# x\n export A = one\nA=two\n9BAD=x") == {'keys': ['A'], 'duplicates': [{'key': 'A', 'line': 3, 'first_line': 2}], 'invalid_lines': [4]}
    # incomplete case
    assert inspect("INCOMPLETE") == {'keys': [], 'duplicates': [], 'invalid_lines': [1]}
    print("PASS dotenv_key_audit (normal, messy, incomplete)")

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            print(json.dumps(inspect(sys.stdin.read()), ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError):
            print(json.dumps({"error": "invalid or incomplete input"}))
            sys.exit(2)
