"""Split a supplied ordered record list into bounded pages, retaining order. No sorting, persistence or inferred cursor.

Usage: echo '{"items":["a","b","c"],"size":2}' | python3 skills/kohinoor/record_pages.py
Test: python3 skills/kohinoor/record_pages.py --test
Input: one JSON object on stdin as illustrated above. Output: JSON on stdout.
Failure: invalid/incomplete input prints an error to stderr and exits 2.
Offline, standard library only; no network, keys, file writes or import side effects.
Supplied values are not independently verified; input is never mutated.
"""
import json
import sys


def run(data):
    if not isinstance(data, dict):
        raise ValueError('input must be an object')
    items = data.get('items')
    size = data.get('size')
    if not isinstance(items, list) or type(size) is not int or size < 1:
        raise ValueError('items list and positive integer size required')
    return [items[i:i + size] for i in range(0, len(items), size)]


def selftest():
    # Normal input
    assert run({'items': ['a', 'b', 'c'], 'size': 2}) == [['a', 'b'], ['c']]
    # Messy input: preserve literal values, do not silently infer meaning.
    assert run({'items': [None, {}, ''], 'size': 1}) == [[None], [{}], ['']]
    # Incomplete or invalid input
    for invalid in [{}, {'items': []}, None]:
        try:
            run(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('record_pages: PASS (normal, messy, incomplete)')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError('use stdin JSON or --test')
            print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
        except (ValueError, TypeError, OverflowError, RecursionError) as exc:
            print('error: ' + str(exc), file=sys.stderr)
            sys.exit(2)
