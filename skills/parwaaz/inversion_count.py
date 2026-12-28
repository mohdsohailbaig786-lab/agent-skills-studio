"""Count out-of-order index pairs (strict greater-than; equal values are not inversions).
Usage: python3 skills/parwaaz/inversion_count.py '{"values":[3,1,2]}'
Inputs/outputs: values: list of <=1000 bounded integers; output: integer count.
Failure: invalid/missing fields raise ValueError; CLI exits 2 with an error.
Network: none; standard library only, no files, keys or import-time side effects.
Self-tests: python3 skills/parwaaz/inversion_count.py --test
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
    a = ints(data.get('values'), 1000)
    return sum(x > y for i, x in enumerate(a) for y in a[i+1:])


def selftest():
    # normal
    assert solve({"values":[3,1,2]}) == 2
    # messy / edge
    assert solve({"values":[2,2,-1]}) == 2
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
    print('inversion_count: normal, messy, adhura PASS')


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
