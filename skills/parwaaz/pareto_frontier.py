"""Return nondominated row indices, minimizing every objective; retain equal rows.

Usage: python3 skills/parwaaz/pareto_frontier.py '{"rows":[[1,4],[2,5],[3,2]]}'
Inputs: one JSON object as illustrated above. Output: JSON result on stdout.
Failure: invalid/incomplete input raises ValueError in run(); CLI exits with error.
Network: none; Python standard library only. No files read or written.
Tests: python3 skills/parwaaz/pareto_frontier.py --test
"""
import argparse
import json


def run(data):
    import math
    rows = data.get('rows')
    if not isinstance(rows, list) or not rows or not isinstance(rows[0], list) or not rows[0]:
        raise ValueError('nonempty rectangular rows required')
    width = len(rows[0])
    if any(not isinstance(r, list) or len(r) != width for r in rows):
        raise ValueError('ragged rows')
    if any(type(x) not in (int, float) or not math.isfinite(x) for r in rows for x in r):
        raise ValueError('finite numeric objectives required')
    return [i for i, r in enumerate(rows) if not any(all(a <= b for a, b in zip(s, r)) and any(a < b for a, b in zip(s, r)) for s in rows)]


def selftest():
    # Normal case.
    assert run({'rows': [[1, 4], [2, 5], [3, 2]]}) == [0, 2]
    # Messy/edge case.
    assert run({'rows': [[1, 1], [1, 1], [2, 2]]}) == [0, 1]
    # Adhura/invalid case: fail closed rather than invent missing input.
    try:
        run({'rows': [[1, 2], [1]]})
    except ValueError:
        pass
    else:
        raise AssertionError('invalid input accepted')
    print('pareto_frontier: 3 tests PASS')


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
          
