"""Count blank CSV cells per record without echoing data.

Usage: python3 csv_blank_cells.py < input.txt
Input: saved UTF-8 text on stdin.
Output: JSON result on stdout. Invalid structured input returns an error and exit 1.
Network: none; Python standard library only.
"""
import argparse
import csv
import json
import sys


def scan(text):
    import csv
    import io
    return [sum(not cell.strip() for cell in row)
            for row in csv.reader(io.StringIO(text, newline=''), strict=True) if row]


def analyze(text):
    try:
        return {"result": scan(text)}
    except (ValueError, csv.Error, RecursionError):
        return {"error": "invalid input"}


def selftest():
    assert analyze("a,b\n1,") == {"result": [0,1]}
    assert analyze("\"a,b\",  ,\n\n") == {"result": [2]}
    assert analyze("\"unfinished") == {"error": "invalid input"}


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
