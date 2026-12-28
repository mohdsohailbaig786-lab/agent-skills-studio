"""Count unordered positive-integer partitions, not coin-change minimums.
Usage: python3 skills/parwaaz/integer_partitions.py '{"n":5}'
Inputs/outputs: n: integer 0..500; output: number of partitions, with p(0)=1.
Failure: invalid/missing fields raise ValueError; CLI exits 2 with an error.
Network: none; standard library only, no files, keys or import-time side effects.
Self-tests: python3 skills/parwaaz/integer_partitions.py --test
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
    n = data.get('n')
    if type(n) is not int or not 0 <= n <= 500:
        raise ValueError('n must be integer 0..500')
    dp = [1] + [0] * n
    for part in range(1, n+1):
        for total in range(part, n+1):
            dp[total] += dp[total-part]
    return dp[n]


def selftest():
    # normal
    assert solve({"n":5}) == 7
    # messy / edge
    assert solve({"n":0}) == 1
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
    print('integer_partitions: normal, messy, adhura PASS')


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
