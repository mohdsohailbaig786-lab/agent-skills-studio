"""Half-open spans of consecutive full-scale or over-range samples.

Usage: python3 rail_run_report.py input.json (or --test).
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
    out = []
    start = None
    for i,v in enumerate(x+[0]):
        if abs(v) >= 1:
            if start is None:
                start = i
        elif start is not None:
            out.append([start,i])
            start = None
    return out


def selftest():
    assert run([0,1,1,0]) == [[1,3]]  # normal
    assert run([-2,0,1]) == [[0,1],[2,3]]  # messy / edge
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
