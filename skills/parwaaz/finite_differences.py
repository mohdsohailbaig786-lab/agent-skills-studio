"""Build successive forward-difference rows for a finite integer sequence; no extrapolation.
Usage: python3 skills/parwaaz/finite_differences.py '{"values":[1,4,9,16]}'
Inputs/outputs: values: 1..100 bounded integers; output: rows from original sequence through one-element row.
Failure: invalid/missing fields raise ValueError; CLI exits 2 with an error.
Network: none; standard library only, no files, keys or import-time side effects.
Self-tests: python3 skills/parwaaz/finite_differences.py --test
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
    row = ints(data.get('values'), 100)
    if not row:
        raise ValueError('nonempty values required')
    rows = [row]
    while len(row) > 1:
        row = [b-a for a, b in zip(row, row[1:])]
        rows.append(row)
    return rows


def selftest():
    # normal
    assert solve({"values":[1,4,9]}) == [[1,4,9],[3,5],[2]]
    # messy / edge
    assert solve({"values":[-2,-2,-2]}) == [[-2,-2,-2],[0,0],[0]]
    # adhura / missing required input
    try:
        solve({})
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
    print('finite_differences: normal, messy, adhura PASS')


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
