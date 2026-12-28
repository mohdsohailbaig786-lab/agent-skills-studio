"""Compute signed day offsets from the first supplied ISO date.

Run: python3 skills/kohinoor/milestone_offsets.py < input.json
Input: JSON object containing a dates list, e.g. {"dates": ["2026-01-01", "2026-01-03"]}.
Output: JSON on stdout. Invalid input prints an error to stderr and exits 2.
Standard library only; no network or file writes. Use --test for selftests.
"""
import argparse
import json
import sys


def run(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('dates'), list):
        raise ValueError('expected a dates list')
    values = payload['dates']
    from datetime import date
    parsed = []
    for value in values:
        if not isinstance(value, str):
            raise ValueError('expected ISO dates')
        day = date.fromisoformat(value)
        if day.isoformat() != value:
            raise ValueError('expected YYYY-MM-DD')
        parsed.append(day)
    return [(day - parsed[0]).days for day in parsed]


def selftest():
    for raw, expected in (
        ("[\"2026-01-01\", \"2026-01-03\"]", "[0, 2]"),
        ("[\"2024-03-01\", \"2024-02-29\", \"2024-03-01\"]", "[0, -1, 0]"),
    ):
        assert run({'dates': json.loads(raw)}) == json.loads(expected)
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
