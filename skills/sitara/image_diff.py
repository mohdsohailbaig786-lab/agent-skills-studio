"""Measure exact per-channel RGB differences between two flat image arrays and bound changed pixels.

Usage: python3 skills/sitara/image_diff.py --data '{"width":2,"before":[[0,0,0],[255,0,0]],"after":[[0,0,0],[254,0,0]]}'
Tests: python3 skills/sitara/image_diff.py --test
Inputs: Matching nonempty lists of RGB integer triples, at most 100000 pixels; positive integer width divides count. Optional channel tolerance 0..255.
Outputs: one JSON object to stdout; no files written or overwritten.
Failure: ValueError for invalid API values; CLI prints argparse error and exits 2
for malformed, incomplete or unknown arguments. Imports have no side effects.
Network: none; Python 3 standard library only. No keys or dependencies.
"""
import argparse
import json
import unittest

def compute(width, before, after, tolerance=0):
    if type(width) is not int or width <= 0:
        raise ValueError('Positive integer width required')
    if type(tolerance) is not int or not 0 <= tolerance <= 255:
        raise ValueError('Tolerance must be in 0..255')
    if not isinstance(before, list) or not isinstance(after, list):
        raise ValueError('Expected pixel lists')
    if not 1 <= len(before) <= 100000 or len(before) != len(after) or len(before) % width:
        raise ValueError('Mismatched or incomplete raster')
    for pixels in (before, after):
        for p in pixels:
            if not isinstance(p, (list, tuple)) or len(p) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in p):
                raise ValueError('Expected RGB integer triples')
    changed = []
    total = 0
    maximum = 0
    for i, (a, b) in enumerate(zip(before, after)):
        delta = [abs(x-y) for x, y in zip(a, b)]
        total += sum(delta)
        maximum = max(maximum, *delta)
        if max(delta) > tolerance:
            changed.append((i % width, i // width))
    box = None
    if changed:
        xs, ys = zip(*changed)
        box = [min(xs), min(ys), max(xs)+1, max(ys)+1]
    return {'changed_pixels': len(changed), 'box_xyxy': box,
            'mean_absolute_channel_error': total/(3*len(before)), 'max_channel_error': maximum}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            r = compute(2, [[0,0,0], [255,0,0]], [[0,0,0], [254,0,0]])
            self.assertEqual(r['box_xyxy'], [1,0,2,1])
            self.assertEqual(r['max_channel_error'], 1)

        def test_messy(self):
            r = compute(1, [[0,0,0]], [[1,0,0]], tolerance=1)
            self.assertEqual(r['changed_pixels'], 0)
            self.assertIsNone(r['box_xyxy'])
            self.assertEqual(r['max_channel_error'], 1)

        def test_adhura(self):
            with self.assertRaises(ValueError):
                compute(2, [[0,0,0]], [[0,0,0]])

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
  
