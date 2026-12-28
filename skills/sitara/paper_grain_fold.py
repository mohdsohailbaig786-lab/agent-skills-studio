"""Compare fold-line direction to grain direction, modulo 180 degrees.

Usage: python3 skills/sitara/paper_grain_fold.py --data '{"grain_deg":0,"fold_deg":180,"tolerance_deg":5}'
Tests: python3 skills/sitara/paper_grain_fold.py --test
Inputs: exactly grain_deg and fold_deg (finite degrees -1000000..1000000 measured from the same axis), tolerance_deg (0..45), numbers/numeric strings. fold_deg means direction ALONG crease, not fold motion. Geometry only, not cracking prediction or physical paper testing.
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
    fields(data, ('grain_deg', 'fold_deg', 'tolerance_deg'))
    grain = number(data['grain_deg'], 'grain_deg', -1000000)
    fold = number(data['fold_deg'], 'fold_deg', -1000000)
    tolerance = number(data['tolerance_deg'], 'tolerance_deg', 0, 45)
    delta = abs((fold - grain) % 180)
    delta = min(delta, 180 - delta)
    return {'deviation_deg': delta, 'parallel': delta <= tolerance,
            'tolerance_deg': tolerance}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            self.assertEqual(plan({'grain_deg': 0, 'fold_deg': 180, 'tolerance_deg': 5}), {'deviation_deg': 0, 'parallel': True, 'tolerance_deg': 5})

        def test_messy(self):
            self.assertEqual(plan({'grain_deg': ' -10 ', 'fold_deg': '80', 'tolerance_deg': ' 0 '})['deviation_deg'], 90); self.assertFalse(plan({'grain_deg': ' -10 ', 'fold_deg': '80', 'tolerance_deg': ' 0 '})['parallel'])

        def test_adhura(self):
            for value in [{}, {'grain_deg': 0, 'fold_deg': 0}, {'grain_deg': 'nan', 'fold_deg': 0, 'tolerance_deg': 1}, {'grain_deg': 0, 'fold_deg': 0, 'tolerance_deg': 46}, {'grain_deg': False, 'fold_deg': 0, 'tolerance_deg': 1}]:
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
  
