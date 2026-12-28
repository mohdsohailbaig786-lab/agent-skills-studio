"""Generate CSS background positions for an existing uniformly spaced sprite atlas; no image composition.

Usage: python3 skills/sitara/sprite_css.py --data '{"columns":2,"count":3,"tile_width":16,"tile_height":16}'
Tests: python3 skills/sitara/sprite_css.py --test
Inputs: Integer columns/count/tile sizes plus optional nonnegative gutter and margin; optional safe CSS class prefix.
Outputs: one JSON object to stdout; no files written or overwritten.
Failure: ValueError for invalid API values; CLI prints argparse error and exits 2
for malformed, incomplete or unknown arguments. Imports have no side effects.
Network: none; Python 3 standard library only. No keys or dependencies.
"""
import argparse
import json
import unittest

import re


def compute(columns, count, tile_width, tile_height, gutter=0, margin=0, prefix='sprite'):
    if any(type(v) is not int or not 1 <= v <= 4096 for v in (columns, count, tile_width, tile_height)):
        raise ValueError('Positive integer values in 1..4096 required')
    if any(type(v) is not int or not 0 <= v <= 4096 for v in (gutter, margin)):
        raise ValueError('Invalid spacing')
    if not isinstance(prefix, str) or not re.fullmatch(r'[a-zA-Z_][a-zA-Z0-9_-]{0,63}', prefix):
        raise ValueError('Unsafe CSS prefix')
    lines = []
    for i in range(count):
        x = margin + (i % columns) * (tile_width + gutter)
        y = margin + (i // columns) * (tile_height + gutter)
        lines.append('.%s-%d { width: %dpx; height: %dpx; background-position: %dpx %dpx; }'
                     % (prefix, i, tile_width, tile_height, -x, -y))
    return {'css': '\n'.join(lines), 'rows': (count+columns-1)//columns}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            r = compute(2, 3, 16, 16)
            self.assertEqual(r['rows'], 2)
            self.assertIn('background-position: 0px -16px', r['css'])

        def test_messy(self):
            self.assertIn('-2px -2px', compute(1, 1, 3, 5, 1, 2, '_icon')['css'])
            with self.assertRaises(ValueError):
                compute(1, 1, 3, 5, prefix='x{}')

        def test_adhura(self):
            with self.assertRaises(ValueError):
                compute(0, 1, 16, 16)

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
  
