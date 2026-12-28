"""Allocate integer seats proportionally; stable input-order ties.

Usage: python3 skills/parwaaz/largest_remainder.py '{"weights":[5,3,2],"total":7}'
Inputs: one JSON object as illustrated above. Output: JSON result on stdout.
Failure: invalid/incomplete input raises ValueError in run(); CLI exits with error.
Network: none; Python standard library only. No files read or written.
Tests: python3 skills/parwaaz/largest_remainder.py --test
"""
import argparse
import json


def run(data):
    weights = data.get('weights')
    total = data.get('total')
    if not isinstance(weights, list) or not weights or type(total) is not int or total < 0:
        raise ValueError('weights and nonnegative integer total required')
    if any(type(w) is not int or w < 0 for w in weights) or sum(weights) == 0:
        raise ValueError('weights must be nonnegative integers with positive sum')
    scale = sum(weights)
    seats = [w * total // scale for w in weights]
    rank = sorted(range(len(weights)), key=lambda i: (-(weights[i] * total % scale), i))
    for i in rank[:total - sum(seats)]:
        seats[i] += 1
    return seats


def selftest():
    # Normal case.
    assert run({'weights': [5, 3, 2], 'total': 7}) == [4, 2, 1]
    # Messy/edge case.
    assert run({'weights': [1, 1, 0], 'total': 1}) == [1, 0, 0]
    # Adhura/invalid case: fail closed rather than invent missing input.
    try:
        run({'weights': [1]})
    except ValueError:
        pass
    else:
        raise AssertionError('invalid input accepted')
    print('largest_remainder: 3 tests PASS')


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
          
