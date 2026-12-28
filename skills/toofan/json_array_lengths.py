"""Count nested JSON arrays by length without echoing values.

Usage: python3 json_array_lengths.py < input.txt
Input: saved UTF-8 text on stdin.
Output: JSON result on stdout. Invalid structured input returns an error and exit 1.
Network: none; Python standard library only.
"""
import argparse
import csv
import json
import sys


def scan(text):
    import json
    from collections import Counter
    pending = [json.loads(text)]
    counts = Counter()
    while pending:
        item = pending.pop()
        if isinstance(item, list):
            counts[str(len(item))] += 1
            pending.extend(item)
        elif isinstance(item, dict):
            pending.extend(item.values())
    return dict(counts)


def analyze(text):
    try:
        return {"result": scan(text)}
    except (ValueError, csv.Error, RecursionError):
        return {"error": "invalid input"}


def selftest():
    assert analyze("[1,2]") == {"result": {"2":1}}
    assert analyze("{\"a\":[ [], [1] ],\"b\":[]}") == {"result": {"0":2,"1":1,"2":1}}
    assert analyze("[") == {"error": "invalid input"}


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
