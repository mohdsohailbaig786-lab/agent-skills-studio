"""Count nonblank lines by their leading spaces and tabs.

Usage: python3 text_indent_profile.py < input.txt
Input: saved UTF-8 text on stdin.
Output: JSON result on stdout. Invalid structured input returns an error and exit 1.
Network: none; Python standard library only.
"""
import argparse
import csv
import json
import sys


def scan(text):
    from collections import Counter
    import re
    counts = Counter()
    for line in text.splitlines():
        if not line.strip():
            continue
        prefix = re.match(r'[ \t]*', line)[0]
        counts[f'{prefix.count(chr(32))} spaces, {prefix.count(chr(9))} tabs'] += 1
    return dict(counts)


def analyze(text):
    try:
        return {"result": scan(text)}
    except (ValueError, csv.Error, RecursionError):
        return {"error": "invalid input"}


def selftest():
    assert analyze("a\n  b") == {"result": {"0 spaces, 0 tabs":1,"2 spaces, 0 tabs":1}}
    assert analyze("\t x\r\n \t y\n\t") == {"result": {"1 spaces, 1 tabs":1,"2 spaces, 1 tabs":1}}
    assert analyze(" \n\t") == {"result": {}}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--test", action="store_true")
    if parser.parse_args().test:
        selftest()
        print("PASS")
        return 0
    try:
        result = analyze(sys.stdin.buffer.read().decode("utf-8"))
    except UnicodeError:
        result = {"error": "invalid UTF-8"}
    print(json.dumps(result, sort_keys=True))
    return int("error" in result)


if __name__ == "__main__":
    raise SystemExit(main())
