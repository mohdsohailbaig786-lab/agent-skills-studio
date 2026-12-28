"""Audit opaque sRGB text/background WCAG contrast (not a full accessibility audit).

Usage: python3 skills/sitara/color_contrast.py --data '{"foreground":"#000000","background":"#ffffff"}'
Tests: python3 skills/sitara/color_contrast.py --test
Inputs: Two six-digit hex colors; whitespace and case are normalized. No alpha or named colors.
Outputs: one JSON object to stdout; no files written or overwritten.
Failure: ValueError for invalid API values; CLI prints argparse error and exits 2
for malformed, incomplete or unknown arguments. Imports have no side effects.
Network: none; Python 3 standard library only. No keys or dependencies.
"""
import argparse
import json
import unittest

import re


def luminance(color):
    if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color.strip()):
        raise ValueError('Expected #RRGGBB')
    color = color.strip()
    rgb = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb]
    return sum(v * w for v, w in zip(linear, (.2126, .7152, .0722)))


def compute(foreground, background):
    a, b = sorted((luminance(foreground), luminance(background)))
    ratio = (b + .05) / (a + .05)
    return {'ratio': round(ratio, 6), 'AA_normal': ratio >= 4.5,
            'AA_large': ratio >= 3, 'AAA_normal': ratio >= 7}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            self.assertEqual(compute('#000000', '#ffffff')['ratio'], 21)
            self.assertTrue(compute('#000000', '#ffffff')['AAA_normal'])

        def test_messy(self):
            self.assertEqual(compute(' #aAbBcC ', '#AABBCC')['ratio'], 1)
            self.assertFalse(compute('#ffffff', '#ffffff')['AA_normal'])

        def test_adhura(self):
            with self.assertRaises(ValueError):
                compute('#fff', '#000000')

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
  
