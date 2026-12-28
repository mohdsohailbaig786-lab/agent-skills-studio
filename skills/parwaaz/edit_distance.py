"""Compute unit-cost Levenshtein distance between two literal strings (Unicode code points, not graphemes).
Usage: python3 skills/parwaaz/edit_distance.py '{"a":"cat","b":"cut"}'
Tests: python3 skills/parwaaz/edit_distance.py --test
Inputs: JSON object; a and b: strings of at most 500 code points each.
Output: JSON result (slice end indices are exclusive).
Failure: invalid/missing input raises ValueError; CLI prints error and exits 2.
Network: none; standard library only, no files, keys or import side effects.
"""
import json
import sys


def solve(data):
    if not isinstance(data, dict):
        raise ValueError('expected JSON object')
    a, b = data.get('a'), data.get('b')
    if not isinstance(a, str) or not isinstance(b, str) or max(len(a), len(b)) > 500:
        raise ValueError('a and b must be strings of length <= 500')
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(new[-1] + 1, row[j] + 1, row[j-1] + (x != y)))
        row = new
    return row[-1]


def selftest():
    # normal
    assert solve({"a":"cat","b":"cut"}) == 1
    # messy / edge
    assert solve({"a":"","b":" a "}) == 3
    # adhura / invalid: absent field, malformed data and non-object
    for bad in ({}, {"a":4,"b":"x"}, None):
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('edit_distance: PASS (normal, messy, adhura)')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if len(sys.argv) != 2:
                raise ValueError('provide one JSON object or --test')
            print(json.dumps(solve(json.loads(sys.argv[1])), ensure_ascii=False))
        except (ValueError, TypeError) as exc:
            print('error: ' + str(exc), file=sys.stderr)
            sys.exit(2)
          
