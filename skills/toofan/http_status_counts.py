"""Count saved HTTP response status lines.

Usage: python3 http_status_counts.py < input.txt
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
    return dict(Counter(m.group(1) for line in text.splitlines()
                        if (m := re.fullmatch(r'HTTP/\d+(?:\.\d+)?[ \t]+([1-5][0-9]{2})(?:[ \t]+.*)?', line.strip()))))


def analyze(text):
    try:
        return {"result": scan(text)}
    except (ValueError, csv.Error, RecursionError):
        return {"error": "invalid input"}


def selftest():
    assert analyze("HTTP/1.1 200 OK\nHTTP/2 200") == {"result": {"200":2}}
    assert analyze("noise\n HTTP/2 404 \nHTTP/3 700") == {"result": {"404":1}}
    assert analyze("HTTP/1.1") == {"result": {}}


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
