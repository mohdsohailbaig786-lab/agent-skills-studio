"""Find field names present in every supplied record.

Run: python3 skills/kohinoor/common_fields.py < input.json
Input: JSON object containing a records list, e.g. {"records": [{"a": 1, "b": 2}, {"a": 3}]}.
Output: JSON on stdout. Invalid input prints an error to stderr and exits 2.
Standard library only; no network or file writes. Use --test for selftests.
"""
import argparse
import json
import sys


def run(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('records'), list):
        raise ValueError('expected a records list')
    values = payload['records']
    if any(not isinstance(record, dict) for record in values):
        raise ValueError('each record must be an object')
    if not values:
        return []
    common = set(values[0])
    for record in values[1:]:
        common.intersection_update(record)
    return sorted(common)


def selftest():
    for raw, expected in (
        ("[{\"a\": 1, \"b\": 2}, {\"a\": 3}]", "[\"a\"]"),
        ("[{\"z\": None, \"A\": 0}, {\"A\": False, \"z\": [], \"x\": 8}]", "[\"A\", \"z\"]"),
    ):
        assert run({'records': json.loads(raw)}) == json.loads(expected)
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
