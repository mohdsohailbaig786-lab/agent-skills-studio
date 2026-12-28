"""Compute exact rational weighted scores, not statistical summaries.

Usage: python3 skills/parwaaz/weighted_score.py '{"values":[80,100],"weights":[3,1]}'
Inputs: one JSON object as illustrated above. Output: JSON result on stdout.
Failure: invalid/incomplete input raises ValueError in run(); CLI exits with error.
Network: none; Python standard library only. No files read or written.
Tests: python3 skills/parwaaz/weighted_score.py --test
"""
import argparse
import json


def run(data):
    from fractions import Fraction
    values, weights = data.get('values'), data.get('weights')
    if not isinstance(values, list) or not isinstance(weights, list) or not values or len(values) != len(weights):
        raise ValueError('equal nonempty values and weights required')
    try:
        if any(type(x) not in (int, str) for x in values + weights):
            raise ValueError('use integers or rational strings')
        v, w = [Fraction(x.strip() if isinstance(x, str) else x) for x in values], [Fraction(x.strip() if isinstance(x, str) else x) for x in weights]
        if any(x < 0 for x in w) or sum(w) == 0:
            raise ValueError('positive total weight required')
        return str(sum(a * b for a, b in zip(v, w)) / sum(w))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError('invalid rational or weight') from exc


def selftest():
    # Normal case.
    assert run({'values': [80, 100], 'weights': [3, 1]}) == '85'
    # Messy/edge case.
    assert run({'values': [' 1/3 ', '2/3'], 'weights': ['1', '1']}) == '1/2'
    # Adhura/invalid case: fail closed rather than invent missing input.
    try:
        run({'values': [3]})
    except ValueError:
        pass
    else:
        raise AssertionError('invalid input accepted')
    print('weighted_score: 3 tests PASS')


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
          
