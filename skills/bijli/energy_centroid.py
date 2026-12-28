"""Energy-weighted sample position; silence returns null.

Usage: python3 energy_centroid.py input.json (or --test).
Input: JSON array of up to 100000 mono samples, each finite and |x| <= 1e6.
Output: the result as JSON on stdout. Invalid input exits with an error.
Network: none; Python standard library only.
"""
import argparse
import json
import math


def run(x):
    if not isinstance(x, list) or len(x) > 100000 or any(
        type(v) not in (int, float) or not -1e6 <= v <= 1e6 for v in x
    ):
        raise ValueError('expected a bounded array of finite mono samples')
    w = [v*v for v in x]
    total = sum(w)
    return sum(i*v for i,v in enumerate(w))/total if total else None


def selftest():
    assert run([1,0,1]) == 1  # normal
    assert run([0,-3,0,0]) == 1  # messy / edge
    try:
        run(None)  # adhura / failure
    except ValueError:
        pass
    else:
        raise AssertionError('missing input accepted')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', nargs='?')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS')
    elif not args.input:
        parser.error('input file required')
    else:
        try:
            with open(args.input, encoding='utf-8') as handle:
                print(json.dumps(run(json.load(handle)), allow_nan=False))
        except (OSError, ValueError) as exc:
            parser.exit(1, f'{exc}\n')
