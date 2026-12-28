"""Fit a nondecreasing sequence by exact unweighted least squares using pooled adjacent violators.
Usage: python3 skills/parwaaz/isotonic_fit.py '{"values":[3,1,2]}'
Inputs/outputs: values: 1..1000 bounded integers; output: exact rational strings, one per input. No weights or decreasing fit.
Failure: invalid/missing fields raise ValueError; CLI exits 2 with an error.
Network: none; standard library only, no files, keys or import-time side effects.
Self-tests: python3 skills/parwaaz/isotonic_fit.py --test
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
    if not a:
        raise ValueError('nonempty values required')
    blocks = []
    for x in a:
        blocks.append([x, 1])
        while len(blocks) > 1 and Fraction(*blocks[-2]) > Fraction(*blocks[-1]):
            s, n = blocks.pop()
            blocks[-1][0] += s
            blocks[-1][1] += n
    return [str(Fraction(s, n)) for s, n in blocks for _ in range(n)]


def selftest():
    # normal
    assert solve({"values":[3,1,2]}) == ["2","2","2"]
    # messy / edge
    assert solve({"values":[0,-1,3]}) == ["-1/2","-1/2","3"]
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
    print('isotonic_fit: normal, messy, adhura PASS')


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
