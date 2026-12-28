"""Estimate running-stitch thread allowance along a straight path in mm.

Usage: python3 skills/sitara/running_stitch_thread.py --data '{"path_mm":1000,"slack_percent":20,"tails_mm":100}'
Tests: python3 skills/sitara/running_stitch_thread.py --test
Inputs: exactly path_mm (0..1000000), slack_percent (0..100), tails_mm (0..1000000), finite numbers/numeric strings. tails_mm is TOTAL for both ends. Model follows full path on both fabric faces, without doubling path; slack covers extra take-up. Not satin fill, thickness simulation or a guaranteed purchase quantity.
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
    fields(data, ('path_mm', 'slack_percent', 'tails_mm'))
    path = number(data['path_mm'], 'path_mm')
    slack = number(data['slack_percent'], 'slack_percent', 0, 100)
    tails = number(data['tails_mm'], 'tails_mm')
    allowance = path * slack / 100
    return {'path_mm': path, 'slack_mm': allowance, 'tails_mm': tails,
            'thread_mm': path + allowance + tails}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            self.assertEqual(plan({'path_mm': 1000, 'slack_percent': 20, 'tails_mm': 100})['thread_mm'], 1300)

        def test_messy(self):
            self.assertEqual(plan({'path_mm': ' 0 ', 'slack_percent': '100', 'tails_mm': ' 25.5 '})['thread_mm'], 25.5)

        def test_adhura(self):
            for value in [{}, {'path_mm': 10, 'slack_percent': 20}, {'path_mm': -1, 'slack_percent': 20, 'tails_mm': 0}, {'path_mm': 10, 'slack_percent': 101, 'tails_mm': 0}, {'path_mm': 'inf', 'slack_percent': 20, 'tails_mm': 0}, {'path_mm': True, 'slack_percent': 20, 'tails_mm': 0}]:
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
  
