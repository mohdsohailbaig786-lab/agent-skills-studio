"""Decompose an explicit zero-based permutation into canonical disjoint cycles, including fixed points.
Usage: python3 skills/parwaaz/permutation_cycles.py '{"mapping":[1,0,2]}'
Tests: python3 skills/parwaaz/permutation_cycles.py --test
Inputs: JSON object; mapping: list containing each integer 0..n-1 once, n <= 10000.
Output: JSON result (slice end indices are exclusive).
Failure: invalid/missing input raises ValueError; CLI prints error and exits 2.
Network: none; standard library only, no files, keys or import side effects.
"""
import json
import sys


def solve(data):
    if not isinstance(data, dict):
        raise ValueError('expected JSON object')
    a = data.get('mapping')
    if not isinstance(a, list) or len(a) > 10000 or any(type(x) is not int for x in a) or sorted(a) != list(range(len(a))):
        raise ValueError('mapping must be a permutation of 0..n-1')
    seen, cycles = set(), []
    for i in range(len(a)):
        if i in seen:
            continue
        cycle, j = [], i
        while j not in seen:
            seen.add(j)
            cycle.append(j)
            j = a[j]
        cycles.append(cycle)
    return cycles


def selftest():
    # normal
    assert solve({"mapping":[1,0,2]}) == [[0,1],[2]]
    # messy / edge
    assert solve({"mapping":[]}) == []
    # adhura / invalid: absent field, malformed data and non-object
    for bad in ({}, {"mapping":[1,1]}, None):
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('permutation_cycles: PASS (normal, messy, adhura)')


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
          
