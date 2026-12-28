"""Expand option axes into ordered combinations; cap output at 10000 rows.

Usage: python3 skills/parwaaz/cartesian_rows.py '{"axes":[["S","M"],["red","blue"]]}'
Inputs: one JSON object as illustrated above. Output: JSON result on stdout.
Failure: invalid/incomplete input raises ValueError in run(); CLI exits with error.
Network: none; Python standard library only. No files read or written.
Tests: python3 skills/parwaaz/cartesian_rows.py --test
"""
import argparse
import json


def run(data):
    from itertools import product
    axes = data.get('axes')
    if not isinstance(axes, list) or not axes or any(not isinstance(a, list) for a in axes):
        raise ValueError('nonempty list of list axes required')
    size = 1
    for axis in axes:
        size *= len(axis)
    if size > 10000:
        raise ValueError('more than 10000 combinations')
    return [list(row) for row in product(*axes)]


def selftest():
    # Normal case.
    assert run({'axes': [[1, 2], ['a']]}) == [[1, 'a'], [2, 'a']]
    # Messy/edge case.
    assert run({'axes': [[1, 1], []]}) == []
    # Adhura/invalid case: fail closed rather than invent missing input.
    try:
        run({})
    except ValueError:
        pass
    else:
        raise AssertionError('invalid input accepted')
    print('cartesian_rows: 3 tests PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('data', nargs='?')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        try:
            value = json.loads(args.data) if args.data is not None else None
            if not isinstance(value, dict):
                raise ValueError('JSON object required')
            print(json.dumps(run(value), allow_nan=False))
        except (ValueError, TypeError, OverflowError) as exc:
            parser.error(str(exc))
          
