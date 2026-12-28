"""Find proposer-optimal stable one-to-one matching with complete strict preference lists (Gale-Shapley).
Usage: python3 skills/parwaaz/stable_matching.py '{"proposers":[[0,1],[1,0]],"receivers":[[1,0],[0,1]]}'
Inputs/outputs: proposers/receivers: equally sized 1..50 matrices; each row permutes IDs 0..n-1. Output: receiver ID per proposer. No ties/incomplete lists.
Failure: invalid/missing fields raise ValueError; CLI exits 2 with an error.
Network: none; standard library only, no files, keys or import-time side effects.
Self-tests: python3 skills/parwaaz/stable_matching.py --test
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
    p, r = data.get('proposers'), data.get('receivers')
    if not isinstance(p, list) or not 1 <= len(p) <= 50 or not isinstance(r, list) or len(r) != len(p):
        raise ValueError('equal nonempty preference matrices required')
    n = len(p)
    for row in p + r:
        if not isinstance(row, list) or len(row) != n or any(type(x) is not int for x in row) or sorted(row) != list(range(n)):
            raise ValueError('each row must permute IDs')
    ranks = [{x: i for i, x in enumerate(row)} for row in r]
    next_choice = [0] * n
    owner = [None] * n
    free = list(range(n))
    while free:
        a = free.pop()
        b = p[a][next_choice[a]]
        next_choice[a] += 1
        old = owner[b]
        if old is None or ranks[b][a] < ranks[b][old]:
            owner[b] = a
            if old is not None:
                free.append(old)
        else:
            free.append(a)
    result = [None] * n
    for b, a in enumerate(owner):
        result[a] = b
    return result


def selftest():
    # normal
    assert solve({"proposers":[[0,1],[1,0]],"receivers":[[1,0],[0,1]]}) == [0,1]
    # messy / edge
    assert solve({"proposers":[[0,1],[0,1]],"receivers":[[1,0],[0,1]]}) == [1,0]
    # adhura / missing required input
    try:
        solve({"proposers":[[0]]})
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
    print('stable_matching: normal, messy, adhura PASS')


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
