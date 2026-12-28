"""Plan non-overlapping circular halftone dots on a square screen.

Usage: python3 skills/sitara/halftone_cell.py --data '{"lpi":100,"coverage":0.5}'
Tests: python3 skills/sitara/halftone_cell.py --test
Inputs: JSON object; lpi 1..1000 lines/inch; coverage 0..pi/4 of the square cell. Numeric strings are accepted; booleans rejected.
Outputs: JSON on stdout; cell_mm and dot_diameter_mm.
Failure: invalid/incomplete input exits 2; test assertion failures exit nonzero.
Network: none; Python standard library only; no import-time actions.
Limits: No raster, screen angle, dot gain or overlapping-dot model.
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
    lpi = number(data, 'lpi', 1, 1000)
    coverage = number(data, 'coverage', 0, math.pi / 4)
    cell = 25.4 / lpi
    return {'cell_mm': cell, 'dot_diameter_mm': 2 * cell * math.sqrt(coverage / math.pi)}


def selftest():
    # normal
    out = plan({'lpi': 100, 'coverage': math.pi / 4})
    assert math.isclose(out['cell_mm'], .254)
    assert math.isclose(out['dot_diameter_mm'], .254)
    # messy
    out = plan({'lpi': ' 50 ', 'coverage': ' 0 '})
    assert out == {'cell_mm': .508, 'dot_diameter_mm': 0.0}
    # adhura
    try:
        plan({'lpi': 100})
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
