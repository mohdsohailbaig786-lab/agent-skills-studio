"""Calculate a bounded focal-point crop rectangle without resizing or opening images.

Usage: python3 skills/sitara/focal_crop.py --data '{"width":1000,"height":500,"aspect":1,"focus_x":1,"focus_y":0.5}'
Tests: python3 skills/sitara/focal_crop.py --test
Inputs: Positive integer source dimensions, positive finite target aspect ratio, normalized focus coordinates [0,1].
Outputs: one JSON object to stdout; no files written or overwritten.
Failure: ValueError for invalid API values; CLI prints argparse error and exits 2
for malformed, incomplete or unknown arguments. Imports have no side effects.
Network: none; Python 3 standard library only. No keys or dependencies.
"""
import argparse
import json
import unittest

import math


def compute(width, height, aspect, focus_x=.5, focus_y=.5):
    if any(type(v) is not int or not 1 <= v <= 100000 for v in (width, height)):
        raise ValueError('Dimensions must be integers in 1..100000')
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in (aspect, focus_x, focus_y)):
        raise ValueError('Expected finite numbers')
    if aspect <= 0 or not 0 <= focus_x <= 1 or not 0 <= focus_y <= 1:
        raise ValueError('Invalid aspect or focal coordinates')
    cw = min(width, max(1, round(height * aspect)))
    ch = min(height, max(1, round(width / aspect)))
    left = max(0, min(width-cw, round(focus_x*width-cw/2)))
    top = max(0, min(height-ch, round(focus_y*height-ch/2)))
    return {'box_xyxy': [left, top, left+cw, top+ch],
            'actual_aspect': cw/ch}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            self.assertEqual(compute(1000, 500, 1)['box_xyxy'], [250, 0, 750, 500])

        def test_messy(self):
            self.assertEqual(compute(1000, 500, 1, 1, 0)['box_xyxy'], [500, 0, 1000, 500])
            self.assertEqual(compute(1, 1, 100)['box_xyxy'], [0, 0, 1, 1])

        def test_adhura(self):
            with self.assertRaises(ValueError):
                compute(0, 500, 1)

    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Cases))
    if not result.wasSuccessful():
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--test', action='store_true')
    group.add_argument('--data', help='JSON object of compute() keyword arguments')
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        data = json.loads(args.data)
        if not isinstance(data, dict):
            raise ValueError('Expected a JSON object')
        print(json.dumps(compute(**data), allow_nan=False))
    except (ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
  
