"""Expand cel holds into inclusive zero-based frame ranges; no rendering.

Usage: python3 skills/sitara/animation_hold_sheet.py --data '{"holds":[{"cel":"A","frames":2},{"cel":"B","frames":3}]}'
Tests: python3 skills/sitara/animation_hold_sheet.py --test
Inputs: exactly holds: 1..1000 objects, each exactly cel (nonblank string <=80 characters) and frames (integer-valued number/string 1..1000000). Total <=1000000; repeated cel labels allowed. Whitespace in labels is stripped.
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
    fields(data, ('holds',))
    holds = data['holds']
    if not isinstance(holds, list) or not 1 <= len(holds) <= 1000:
        raise ValueError('Expected 1..1000 holds')
    rows, cursor = [], 0
    for row in holds:
        fields(row, ('cel', 'frames'))
        label = row['cel']
        if not isinstance(label, str) or not 1 <= len(label.strip()) <= 80:
            raise ValueError('Cel must be a nonblank label of at most 80 characters')
        count = number(row['frames'], 'frames', 1)
        if not count.is_integer() or cursor + count > 1000000:
            raise ValueError('Integer holds required; total at most 1000000 frames')
        count = int(count)
        rows.append({'cel': label.strip(), 'start_frame': cursor,
                     'end_frame': cursor + count - 1, 'frames': count})
        cursor += count
    return {'holds': rows, 'total_frames': cursor}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            self.assertEqual(plan({'holds': [{'cel': 'A', 'frames': 2}, {'cel': 'B', 'frames': 3}]}), {'holds': [{'cel': 'A', 'start_frame': 0, 'end_frame': 1, 'frames': 2}, {'cel': 'B', 'start_frame': 2, 'end_frame': 4, 'frames': 3}], 'total_frames': 5})

        def test_messy(self):
            self.assertEqual(plan({'holds': [{'cel': ' A ', 'frames': ' 1.0 '}]})['holds'][0], {'cel': 'A', 'start_frame': 0, 'end_frame': 0, 'frames': 1})

        def test_adhura(self):
            for value in [{}, {'holds': []}, {'holds': [{'cel': 'A'}]}, {'holds': [{'cel': 'A', 'frames': 1.5}]}, {'holds': [{'cel': 'A', 'frames': True}]}, {'holds': [{'cel': ' ', 'frames': 1}]}]:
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
  
