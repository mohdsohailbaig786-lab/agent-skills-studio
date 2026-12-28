"""Return the distance to the next strictly larger value at each position, or zero.

Usage: python3 skills/parwaaz/next_warmer.py '{"values":[2,4,3]}'
Input: JSON object with an integer list (up to 10000 items; no booleans).
Output: JSON. Invalid or missing input exits 2. Standard library only; offline.
"""
import json
import sys


def solve(data):
    x = data.get('values') if isinstance(data, dict) else None
    if not isinstance(x, list) or len(x) > 10000 or any(type(v) is not int for v in x):
        raise ValueError('expected an integer list of at most 10000 items')
    out = [0] * len(x)
    stack = []
    for i,v in enumerate(x):
        while stack and x[stack[-1]] < v:
            j = stack.pop()
            out[j] = i-j
        stack.append(i)
    return out


def selftest():
    assert solve({'values': [2,4,3]}) == [1,0,0], 'normal'
    assert solve({'values': [2,2,1,3]}) == [3,2,1,0], 'messy'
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
