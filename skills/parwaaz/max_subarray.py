"""Find the maximum-sum nonempty contiguous integer slice; ties use earliest start then earliest end.
Usage: python3 skills/parwaaz/max_subarray.py '{"values":[-2,3,-1]}'
Tests: python3 skills/parwaaz/max_subarray.py --test
Inputs: JSON object; values: 1..10000 integers; booleans rejected.
Output: JSON result (slice end indices are exclusive).
Failure: invalid/missing input raises ValueError; CLI prints error and exits 2.
Network: none; standard library only, no files, keys or import side effects.
"""
import json
import sys


def solve(data):
    if not isinstance(data, dict):
        raise ValueError('expected JSON object')
    a = data.get('values')
    if not isinstance(a, list) or not 1 <= len(a) <= 10000 or any(type(x) is not int for x in a):
        raise ValueError('values must be a nonempty bounded integer list')
    best, start, end = a[0], 0, 1
    current, left = a[0], 0
    for i in range(1, len(a)):
        if current < 0:
            current, left = a[i], i
        else:
            current += a[i]
        if current > best:
            best, start, end = current, left, i + 1
    return {'sum': best, 'start': start, 'end': end}


def selftest():
    # normal
    assert solve({"values":[-2,3,-1]}) == {"sum":3,"start":1,"end":2}
    # messy / edge
    assert solve({"values":[-4,-1,-1]}) == {"sum":-1,"start":1,"end":2}
    # adhura / invalid: absent field, malformed data and non-object
    for bad in ({}, {"values":[]}, None):
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('max_subarray: PASS (normal, messy, adhura)')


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
          
