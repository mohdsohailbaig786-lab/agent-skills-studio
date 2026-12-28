"""Count occurrences of exact item labels.

Run: python3 skills/kohinoor/inventory_counts.py < input.json
Input: JSON object containing a items list, e.g. {"items": ["pen", "pen"]}.
Output: JSON on stdout. Invalid input prints an error to stderr and exits 2.
Standard library only; no network or file writes. Use --test for selftests.
"""
import argparse
import json
import sys


def run(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('items'), list):
        raise ValueError('expected a items list')
    values = payload['items']
    out = {}
    for item in values:
        if not isinstance(item, str) or not item.strip():
            raise ValueError('expected nonblank item labels')
        out[item] = out.get(item, 0) + 1
    return out


def selftest():
    for raw, expected in (
        ("[\"pen\", \"pen\"]", "{\"pen\": 2}"),
        ("[\"a\", \"A\", \" a \", \"a\"]", "{\"a\": 2, \"A\": 1, \" a \": 1}"),
    ):
        assert run({'items': json.loads(raw)}) == json.loads(expected)
    try:
        run({})
    except ValueError:
        return
    raise AssertionError('incomplete input was accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        print('PASS')
        return 0
    try:
        result = run(json.load(sys.stdin))
    except ValueError as exc:
        print(f'Invalid input: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
