"""Encode bounded flat pixel-index sequences as lossless value/count runs for pixel-art transport.

Usage: python3 skills/sitara/pixel_runs.py --data '{"pixels":[1,1,1,2,2,0]}'
Tests: python3 skills/sitara/pixel_runs.py --test
Inputs: JSON list of 0..255 integer palette indices, at most 100000; empty list is valid. Returns runs and pixel count; no palette inference.
Outputs: one JSON object to stdout; no files written or overwritten.
Failure: ValueError for invalid API values; CLI prints argparse error and exits 2
for malformed, incomplete or unknown arguments. Imports have no side effects.
Network: none; Python 3 standard library only. No keys or dependencies.
"""
import argparse
import json
import unittest

def compute(pixels):
    if not isinstance(pixels, list) or len(pixels) > 100000:
        raise ValueError('Expected at most 100000 palette indices')
    if any(type(v) is not int or not 0 <= v <= 255 for v in pixels):
        raise ValueError('Indices must be integers in 0..255')
    runs = []
    for value in pixels:
        if runs and runs[-1][0] == value:
            runs[-1][1] += 1
        else:
            runs.append([value, 1])
    return {'runs': runs, 'count': len(pixels)}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            r = compute([1, 1, 1, 2, 2, 0])
            self.assertEqual(r['runs'], [[1, 3], [2, 2], [0, 1]])
            self.assertEqual([v for v, n in r['runs'] for _ in range(n)], [1, 1, 1, 2, 2, 0])

        def test_messy(self):
            self.assertEqual(compute([]), {'runs': [], 'count': 0})
            self.assertEqual(compute([255, 0, 255])['count'], 3)

        def test_adhura(self):
            with self.assertRaises(ValueError):
                compute([1, None])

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
  
