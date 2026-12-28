"""Plan print trim, bleed and safe rectangles in millimetres and raster canvas pixels.

Usage: python3 skills/sitara/print_bleed.py --data '{"width_mm":90,"height_mm":50,"bleed_mm":3,"safe_mm":4,"dpi":300}'
Tests: python3 skills/sitara/print_bleed.py --test
Inputs: Finite numeric millimetres and DPI; positive trim and DPI, nonnegative bleed/safe; safe inset must leave positive area.
Outputs: one JSON object to stdout; no files written or overwritten.
Failure: ValueError for invalid API values; CLI prints argparse error and exits 2
for malformed, incomplete or unknown arguments. Imports have no side effects.
Network: none; Python 3 standard library only. No keys or dependencies.
"""
import argparse
import json
import unittest

import math


def compute(width_mm, height_mm, bleed_mm=3, safe_mm=4, dpi=300):
    values = (width_mm, height_mm, bleed_mm, safe_mm, dpi)
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in values):
        raise ValueError('Expected finite numbers')
    if min(width_mm, height_mm, dpi) <= 0 or min(bleed_mm, safe_mm) < 0:
        raise ValueError('Invalid dimensions')
    if 2 * safe_mm >= min(width_mm, height_mm):
        raise ValueError('Safe inset consumes trim')
    w, h, b, s = width_mm, height_mm, bleed_mm, safe_mm
    pixels = [math.ceil((v + 2*b) * dpi / 25.4) for v in (w, h)]
    if max(pixels) > 100000:
        raise ValueError('Canvas exceeds 100000 pixels per axis')
    return {'canvas_mm': [w+2*b, h+2*b], 'canvas_px': pixels,
            'trim_xyxy_mm': [b, b, b+w, b+h],
            'safe_xyxy_mm': [b+s, b+s, b+w-s, b+h-s]}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            r = compute(90, 50)
            self.assertEqual(r['canvas_mm'], [96, 56])
            self.assertEqual(r['canvas_px'], [1134, 662])

        def test_messy(self):
            self.assertEqual(compute(20, 10, 0, 0, 25.4)['canvas_px'], [20, 10])
            with self.assertRaises(ValueError):
                compute(20, 10, safe_mm=5)

        def test_adhura(self):
            with self.assertRaises(ValueError):
                compute(float('nan'), 50)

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
  
