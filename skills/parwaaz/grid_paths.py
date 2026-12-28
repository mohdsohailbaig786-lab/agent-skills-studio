"""Count right/down lattice paths avoiding blocked cells.
Usage: python3 skills/parwaaz/grid_paths.py '{"rows":2,"cols":3,"blocked":[]}'
Inputs/outputs: rows/cols: 1..100 integers; blocked: <=10000 [row,col] coordinates, duplicates ignored. Output: exact count.
Failure: invalid/missing fields raise ValueError; CLI exits 2 with an error.
Network: none; standard library only, no files, keys or import-time side effects.
Self-tests: python3 skills/parwaaz/grid_paths.py --test
"""
import json
import sys
from fractions import Fraction


def ints(value, cap):
    if not isinstance(value, list) or len(value) > cap or any(type(x) is not int or abs(x) > 10**9 for x in value):
        raise ValueError('expected bounded integer list')
    return list(value)


def solve(data):
    if not isinstance(data, dict):
        raise ValueError('JSON object required')
    rows, cols = data.get('rows'), data.get('cols')
    if any(type(x) is not int or not 1 <= x <= 100 for x in (rows, cols)):
        raise ValueError('rows and cols must be 1..100')
    cells = data.get('blocked')
    if not isinstance(cells, list) or len(cells) > 10000:
        raise ValueError('blocked list required')
    blocked = set()
    for cell in cells:
        if not isinstance(cell, list) or len(cell) != 2 or any(type(x) is not int for x in cell):
            raise ValueError('invalid cell')
        r, c = cell
        if not (0 <= r < rows and 0 <= c < cols):
            raise ValueError('cell outside grid')
        blocked.add((r, c))
    dp = [0] * cols
    dp[0] = 1
    for r in range(rows):
        for c in range(cols):
            if (r, c) in blocked:
                dp[c] = 0
            elif c:
                dp[c] += dp[c-1]
    return dp[-1]


def selftest():
    # normal
    assert solve({"rows":2,"cols":3,"blocked":[]}) == 3
    # messy / edge
    assert solve({"rows":2,"cols":2,"blocked":[[0,0],[0,0]]}) == 0
    # adhura / missing required input
    try:
        solve({"rows":2})
    except ValueError:
        pass
    else:
        raise AssertionError('missing input accepted')
    # Additional malformed-input checks, including bool/int confusion.
    for bad in (None, [], {'values': [True]}, {'n': True}):
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('grid_paths: normal, messy, adhura PASS')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if len(sys.argv) != 2 or len(sys.argv[1]) > 200000:
                raise ValueError('provide one bounded JSON object')
            print(json.dumps(solve(json.loads(sys.argv[1]))))
        except (ValueError, TypeError, KeyError) as exc:
            print('error: ' + str(exc), file=sys.stderr)
            sys.exit(2)
