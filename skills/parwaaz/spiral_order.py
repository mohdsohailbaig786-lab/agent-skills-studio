"""Traverse a rectangular integer matrix clockwise from its top-left corner without mutating input.
Usage: python3 skills/parwaaz/spiral_order.py '{"matrix":[[1,2],[3,4]]}'
Tests: python3 skills/parwaaz/spiral_order.py --test
Inputs: JSON object; matrix: rectangular list of integer rows, at most 10000 cells and 1000 rows.
Output: JSON result (slice end indices are exclusive).
Failure: invalid/missing input raises ValueError; CLI prints error and exits 2.
Network: none; standard library only, no files, keys or import side effects.
"""
import json
import sys


def solve(data):
    if not isinstance(data, dict):
        raise ValueError('expected JSON object')
    a = data.get('matrix')
    if not isinstance(a, list) or len(a) > 1000 or any(not isinstance(r, list) for r in a):
        raise ValueError('matrix must contain rows')
    width = len(a[0]) if a else 0
    if len(a) * width > 10000 or any(len(r) != width or any(type(x) is not int for x in r) for r in a):
        raise ValueError('matrix must be bounded rectangular integers')
    top, bottom, left, right = 0, len(a)-1, 0, width-1
    out = []
    while top <= bottom and left <= right:
        out.extend(a[top][left:right+1]); top += 1
        for r in range(top, bottom+1):
            out.append(a[r][right])
        right -= 1
        if top <= bottom:
            out.extend(reversed(a[bottom][left:right+1])); bottom -= 1
        if left <= right:
            for r in range(bottom, top-1, -1):
                out.append(a[r][left])
            left += 1
    return out


def selftest():
    # normal
    assert solve({"matrix":[[1,2],[3,4]]}) == [1,2,4,3]
    # messy / edge
    assert solve({"matrix":[[],[]]}) == []
    # adhura / invalid: absent field, malformed data and non-object
    for bad in ({}, {"matrix":[[1],[2,3]]}, None):
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('spiral_order: PASS (normal, messy, adhura)')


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
          
