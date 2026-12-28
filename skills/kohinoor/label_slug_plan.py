"""Propose ASCII labels and report collisions without renaming.

Run: python3 skills/kohinoor/label_slug_plan.py < input.json
Input: JSON object containing a labels list, e.g. {"labels": ["New Note"]}.
Output: JSON on stdout. Invalid input prints an error to stderr and exits 2.
Standard library only; no network or file writes. Use --test for selftests.
"""
import argparse
import json
import sys


def run(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('labels'), list):
        raise ValueError('expected a labels list')
    values = payload['labels']
    import re
    slugs, positions = [], {}
    for label in values:
        if not isinstance(label, str) or not label.strip():
            raise ValueError('expected nonblank labels')
        slug = re.sub(r'[^a-z0-9]+', '-', label.lower()).strip('-') or None
        if slug is not None:
            positions.setdefault(slug, []).append(len(slugs))
        slugs.append(slug)
    return {'slugs': slugs, 'collisions': {k: v for k, v in positions.items() if len(v) > 1}}


def selftest():
    for raw, expected in (
        ("[\"New Note\"]", "{\"slugs\": [\"new-note\"], \"collisions\": {}}"),
        ("[\" A/B \", \"a-b\", \"東京\"]", "{\"slugs\": [\"a-b\", \"a-b\", null], \"collisions\": {\"a-b\": [0, 1]}}"),
    ):
        assert run({'labels': json.loads(raw)}) == json.loads(expected)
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
