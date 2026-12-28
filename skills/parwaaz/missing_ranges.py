"""Return inclusive missing integer ranges between the smallest and largest observed values.

Usage: python3 skills/parwaaz/missing_ranges.py '{"values":[1,4]}'
Input: JSON object with an integer list (up to 10000 items; no booleans).
Output: JSON. Invalid or missing input exits 2. Standard library only; offline.
"""
import json
import sys


def solve(data):
    x = data.get('values') if isinstance(data, dict) else None
    if not isinstance(x, list) or len(x) > 10000 or any(type(v) is not int for v in x):
        raise ValueError('expected an integer list of at most 10000 items')
    a = sorted(set(x))
    return [[l+1,r-1] for l,r in zip(a,a[1:]) if r-l > 1]


def selftest():
    assert solve({'values': [1,4]}) == [[2,3]], 'normal'
    assert solve({'values': [5,1,1,2,-1]}) == [[0,0],[3,4]], 'messy'
    try:
        solve({})
    except ValueError:
        pass
    else:
        raise AssertionError('adhura: accepted missing input')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
        print('PASS')
    else:
        try:
            if len(sys.argv) != 2:
                raise ValueError('expected one JSON object')
            print(json.dumps(solve(json.loads(sys.argv[1]))))
        except ValueError as exc:
            print(exc, file=sys.stderr)
            sys.exit(2)
