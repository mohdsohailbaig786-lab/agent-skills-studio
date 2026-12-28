"""Center a rectangular art-mat window in millimetres; planning, not cutting.

Usage: python3 skills/sitara/mat_window.py --data '{"mat_width_mm":300,"mat_height_mm":400,"opening_width_mm":200,"opening_height_mm":280}'
Tests: python3 skills/sitara/mat_window.py --test
Inputs: exactly four dimensions as above, finite numbers or numeric strings in (0, 1000000]. Opening must fit strictly inside mat; no blade compensation.
Outputs: JSON on stdout. No file reads/writes or import-time side effects.
Failure: malformed, missing, unknown or out-of-range fields raise ValueError in
plan(); CLI reports errors on stderr and exits 2; failed selftests exit 1.
Network: none; offline Python standard library only, no credentials or installs.
"""
import argparse
import json
import math
import unittest


def number(value, name, low=0, high=1000000):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(name + ' must be a finite number')
    try:
        result = float(value)
    except (ValueError, OverflowError):
        raise ValueError(name + ' must be a finite number') from None
    if not math.isfinite(result) or not low <= result <= high:
        raise ValueError(name + ' out of range')
    return result


def fields(data, required):
    if not isinstance(data, dict) or set(data) != set(required):
        raise ValueError('Expected exactly: ' + ', '.join(required))


def plan(data):
    keys = ('mat_width_mm', 'mat_height_mm', 'opening_width_mm', 'opening_height_mm')
    fields(data, keys)
    w, h, ow, oh = [number(data[k], k) for k in keys]
    if min(w, h, ow, oh) <= 0 or ow >= w or oh >= h:
        raise ValueError('Positive opening must fit strictly inside positive mat')
    x, y = (w - ow) / 2, (h - oh) / 2
    return {'left_mm': x, 'right_mm': x, 'top_mm': y, 'bottom_mm': y,
            'window_mm': [x, y, x + ow, y + oh]}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            self.assertEqual(plan(dict(mat_width_mm=300, mat_height_mm=400, opening_width_mm=200, opening_height_mm=280))['window_mm'], [50, 60, 250, 340])

        def test_messy(self):
            self.assertEqual(plan(dict(mat_width_mm=' 10 ', mat_height_mm='12', opening_width_mm='3', opening_height_mm='5'))['window_mm'], [3.5, 3.5, 6.5, 8.5])

        def test_adhura(self):
            for value in [{}, None, dict(mat_width_mm=10, mat_height_mm=12, opening_width_mm=10, opening_height_mm=5), dict(mat_width_mm=True, mat_height_mm=12, opening_width_mm=3, opening_height_mm=5), dict(mat_width_mm='NaN', mat_height_mm=12, opening_width_mm=3, opening_height_mm=5)]:
                with self.subTest(value=value), self.assertRaises(ValueError):
                    plan(value)

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Cases)).wasSuccessful()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--test', action='store_true')
    group.add_argument('--data', help='JSON object; see module docstring')
    args = parser.parse_args()
    if args.test:
        return 0 if selftest() else 1
    try:
        print(json.dumps(plan(json.loads(args.data)), allow_nan=False, sort_keys=True))
    except (ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
