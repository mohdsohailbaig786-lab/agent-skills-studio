"""Compare counted words per supplied section against explicit limits.

Run: python3 skills/kohinoor/section_budget.py < input.json
Input: JSON object containing a sections list, e.g. {"sections": [{"text": "one two", "limit": 3}]}.
Output: JSON on stdout. Invalid input prints an error to stderr and exits 2.
Standard library only; no network or file writes. Use --test for selftests.
"""
import argparse
import json
import sys


def run(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('sections'), list):
        raise ValueError('expected a sections list')
    values = payload['sections']
    out = []
    for section in values:
        if not isinstance(section, dict):
            raise ValueError('expected section objects')
        text, limit = section.get('text'), section.get('limit')
        if not isinstance(text, str) or type(limit) is not int or limit < 0:
            raise ValueError('section needs text and a nonnegative integer limit')
        count = len(text.split())
        out.append({'words': count, 'remaining': limit - count})
    return out


def selftest():
    for raw, expected in (
        ("[{\"text\": \"one two\", \"limit\": 3}]", "[{\"words\": 2, \"remaining\": 1}]"),
        ("[{\"text\": \" a\\t b\\n c \", \"limit\": 1}, {\"text\": \"  \", \"limit\": 0}]", "[{\"words\": 3, \"remaining\": -2}, {\"words\": 0, \"remaining\": 0}]"),
    ):
        assert run({'sections': json.loads(raw)}) == json.loads(expected)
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
