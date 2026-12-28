"""Count explicit HTML lang attributes in saved markup.

Usage: python3 html_lang_inventory.py < input.txt
Input: saved UTF-8 text on stdin.
Output: JSON result on stdout. Invalid structured input returns an error and exit 1.
Network: none; Python standard library only.
"""
import argparse
import csv
import json
import sys


def scan(text):
    from html.parser import HTMLParser
    from collections import Counter
    counts = Counter()
    class Parser(HTMLParser):
        def handle_starttag(self, tag, attrs):
            for key, value in attrs:
                if key == 'lang':
                    counts[(value or '').strip().lower()] += 1
    parser = Parser()
    parser.feed(text)
    parser.close()
    return dict(counts)


def analyze(text):
    try:
        return {"result": scan(text)}
    except (ValueError, csv.Error, RecursionError):
        return {"error": "invalid input"}


def selftest():
    assert analyze("<html lang=\"en\">") == {"result": {"en":1}}
    assert analyze("<!-- <div lang=x> --><p LANG=\" FR \"><i lang>") == {"result": {"fr":1,"":1}}
    assert analyze("<p lang=\"en") == {"result": {}}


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
