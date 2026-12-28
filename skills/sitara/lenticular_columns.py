"""Plan the source-view index for each output column of a lenticular interlace.

Usage: python3 skills/sitara/lenticular_columns.py --data '{"views":3,"width":12,"stripe_px":1,"phase":0}'
Tests: python3 skills/sitara/lenticular_columns.py --test
Inputs: JSON object; views integer 2..32; width integer 1..10000; stripe_px integer 1..1000; phase integer 0..31 less than views. Numeric strings are accepted; booleans rejected.
Outputs: JSON on stdout; view_for_column integer array and period_px.
Failure: invalid/incomplete input exits 2; test assertion failures exit nonzero.
Network: none; Python standard library only; no import-time actions.
Limits: Column assignment only; no image decoding, lens calibration, subpixel correction or physical print guarantee.
"""
import argparse
import json
import math


def number(data, key, low, high):
    value = data[key]
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError(key + ': number required')
    value = float(value)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(key + ': out of range')
    return value


def plan(data):
    limits = {'views': (2, 32), 'width': (1, 10000), 'stripe_px': (1, 1000), 'phase': (0, 31)}
    values = {}
    for key, bounds in limits.items():
        value = number(data, key, *bounds)
        if not value.is_integer():
            raise ValueError(key + ': integer required')
        values[key] = int(value)
    n, width, stripe, phase = (values[k] for k in ('views', 'width', 'stripe_px', 'phase'))
    if phase >= n:
        raise ValueError('phase must be less than views')
    return {'period_px': n * stripe,
            'view_for_column': [(x // stripe + phase) % n for x in range(width)]}


def selftest():
    # normal
    out = plan({'views': 3, 'width': 7, 'stripe_px': 1, 'phase': 0})
    assert out == {'period_px': 3, 'view_for_column': [0, 1, 2, 0, 1, 2, 0]}
    # messy
    out = plan({'views': ' 2 ', 'width': '5', 'stripe_px': ' 2 ', 'phase': '1'})
    assert out == {'period_px': 4, 'view_for_column': [1, 1, 0, 0, 1]}
    # adhura
    try:
        plan({'views': 2, 'width': 3, 'stripe_px': 1, 'phase': 2})
    except (ValueError, KeyError, TypeError):
        pass
    else:
        raise AssertionError('adhura must fail')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--data', help='JSON object described above')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('normal, messy, adhura: PASS')
        return
    try:
        if args.data is None or len(args.data) > 100000:
            raise ValueError('--data required, at most 100000 characters')
        data = json.loads(args.data)
        if not isinstance(data, dict):
            raise ValueError('JSON object required')
        print(json.dumps(plan(data), allow_nan=False, sort_keys=True))
    except (ValueError, TypeError, KeyError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
