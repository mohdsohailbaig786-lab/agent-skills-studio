"""Process mono audio through a feedback Schroeder all-pass delay section.
Usage: python3 skills/bijli/schroeder_allpass.py input.json
Example JSON input: {"samples":[1,0,0],"delay":1,"gain":0.5}
Output: one JSON object on stdout, no files written.
Input: object with samples (0..2048 finite numbers, absolute value <=1000000)
and the controls in the example. Numeric strings and booleans are rejected.
Unknown keys ignored. JSON is limited to 1000000 characters.
Failures: invalid/missing input or I/O prints an error to stderr and exits 2.
Network: none; Python standard library only; imports have no I/O effects.
Limits: y[n]=-g*x[n]+x[n-delay]+g*y[n-delay], zero initial state. Delay 1..2048 samples, abs(gain)<1. Output retains input length (tail truncated), no dry mix; not a one-tap echo or FIR convolution.
Tests: python3 skills/bijli/schroeder_allpass.py --test
"""
import argparse
import json
import math
import statistics
import sys
import unittest


def number(v, label, low, high):
    if type(v) not in (int, float) or not low <= v <= high or not math.isfinite(v):
        raise ValueError(label + " must be a finite number in range")
    return float(v)


def process(d):
    if not isinstance(d, dict):
        raise ValueError("input must be an object")
    x = d.get("samples")
    if not isinstance(x, list) or len(x) > 2048:
        raise ValueError("samples must be an array of at most 2048 numbers")
    x = [number(v, "sample", -1000000, 1000000) for v in x]
    delay = d.get("delay")
    if type(delay) is not int or not 1 <= delay <= 2048:
        raise ValueError("delay must be integer 1..2048")
    gain = number(d.get("gain"), "gain", -0.999999, 0.999999)
    y = []
    for i, v in enumerate(x):
        y.append(-gain*v + (x[i-delay] + gain*y[i-delay] if i >= delay else 0))
    return {"samples": y}


class Tests(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(process({"samples": [1, 0, 0], "delay": 1, "gain": 0.5})["samples"], [-0.5, 0.75, 0.375])

    def test_messy(self):
        self.assertEqual(process({"samples": [], "delay": 2, "gain": 0})["samples"], [])
        self.assertEqual(process({"samples": [1, -2, 3], "delay": 1, "gain": 0})["samples"], [0, 1, -2])

    def test_adhura(self):
        for bad in [None, {}, {"samples": [True]}, {"samples": ["1"]}, {"samples": [float("nan")]}, {"samples": [1000001]}, {"samples": [0] * 2049}, {"samples": [1], "delay": 0, "gain": 0.5}]:
            with self.assertRaises(ValueError):
                process(bad)


def selftest():
    result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    return result.wasSuccessful()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        return 0 if selftest() else 1
    try:
        if not args.input:
            raise ValueError("input JSON path required")
        with open(args.input, encoding="utf-8") as handle:
            raw = handle.read(1000001)
        if len(raw) > 1000000:
            raise ValueError("JSON input too large")
        print(json.dumps(process(json.loads(raw)), allow_nan=False))
        return 0
    except (ValueError, TypeError, OSError, OverflowError, RecursionError) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
