"""Count Markdown link-reference definitions by normalized label.

Usage: python3 markdown_link_refs.py < input.txt
Input: saved UTF-8 text on stdin.
Output: JSON result on stdout. Invalid structured input returns an error and exit 1.
Network: none; Python standard library only.
"""
import argparse
import csv
import json
import sys


def scan(text):
    import re
    from collections import Counter
    counts = Counter()
    for line in text.splitlines():
        match = re.fullmatch(r' {0,3}\[([^\[\]]+)\]:[ \t]*\S.*', line)
        if match:
            label = ' '.join(match.group(1).split()).casefold()
            if label and not label.startswith('^'):
                counts[label] += 1
    return dict(counts)


def analyze(text):
    try:
        return {"result": scan(text)}
    except (ValueError, csv.Error, RecursionError):
        return {"error": "invalid input"}


def selftest():
    assert analyze("[One]: /a") == {"result": {"one":1}}
    assert analyze("  [A  B]: /a\n[a b]: /b\n[^n]: note") == {"result": {"a b":2}}
    assert analyze("[one]:") == {"result": {}}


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
