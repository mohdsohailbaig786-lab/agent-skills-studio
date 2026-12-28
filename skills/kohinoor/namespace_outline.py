"""Group explicit names by the prefix before their last dot.

Run: python3 skills/kohinoor/namespace_outline.py < input.json
Input: JSON object containing a names list, e.g. {"names": ["a.b", "a.c"]}.
Output: JSON on stdout. Invalid input prints an error to stderr and exits 2.
Standard library only; no network or file writes. Use --test for selftests.
"""
import argparse
import json
import sys


def run(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('names'), list):
        raise ValueError('expected a names list')
    values = payload['names']
    out = {}
    for name in values:
        if not isinstance(name, str) or any(not p.strip() for p in name.split('.')):
            raise ValueError('expected nonblank dot-separated names')
        prefix, _, leaf = name.rpartition('.')
        bucket = out.setdefault(prefix, [])
        if leaf not in bucket:
            bucket.append(leaf)
    return out


def selftest():
    for raw, expected in (
        ("[\"a.b\", \"a.c\"]", "{\"a\": [\"b\", \"c\"]}"),
        ("[\"root\", \"a.b.c\", \"a.b.c\"]", "{\"\": [\"root\"], \"a.b\": [\"c\"]}"),
    ):
        assert run({'names': json.loads(raw)}) == json.loads(expected)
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
