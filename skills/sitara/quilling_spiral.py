"""Estimate paper length in a tightly wound quilling coil by annular area.

Usage: python3 skills/sitara/quilling_spiral.py --data '{"outer_mm":20,"core_mm":2,"thickness_mm":0.1}'
Tests: python3 skills/sitara/quilling_spiral.py --test
Inputs: JSON object; outer_mm .01..1000 and core_mm 0..1000 are diameters; thickness_mm .001..10. Numeric strings are accepted; booleans rejected.
Outputs: JSON on stdout; length_mm and radial_layers.
Failure: invalid/incomplete input exits 2; test assertion failures exit nonzero.
Network: none; Python standard library only; no import-time actions.
Limits: Ideal gap-free coil; excludes glue, paper compression, lead-in and waste. Not an Archimedean path integration.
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
    outer = number(data, 'outer_mm', .01, 1000)
    core = number(data, 'core_mm', 0, 1000)
    thickness = number(data, 'thickness_mm', .001, 10)
    if core >= outer or thickness > (outer - core) / 2:
        raise ValueError('coil must contain at least one radial layer')
    return {'length_mm': math.pi * (outer * outer - core * core) / (4 * thickness),
            'radial_layers': (outer - core) / (2 * thickness)}


def selftest():
    # normal
    out = plan({'outer_mm': 20, 'core_mm': 2, 'thickness_mm': .1})
    assert math.isclose(out['length_mm'], 990 * math.pi)
    assert out['radial_layers'] == 90
    # messy
    out = plan({'outer_mm': ' 10 ', 'core_mm': '0', 'thickness_mm': ' .5 '})
    assert math.isclose(out['length_mm'], 50 * math.pi)
    assert out['radial_layers'] == 10
    # adhura
    try:
        plan({'outer_mm': 2, 'core_mm': 3, 'thickness_mm': .1})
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
