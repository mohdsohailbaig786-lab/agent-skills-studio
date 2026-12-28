"""Apply an instantaneous hard-knee amplitude-domain compressor.
Usage: python3 skills/bijli/static_compressor.py input.json
Example JSON input: {"samples":[0.5,2,-2],"threshold":1,"ratio":2}
Output: one JSON object on stdout, no files written.
Input: object with samples (0..2048 finite numbers, absolute value <=1000000)
and the controls in the example. Numeric strings and booleans are rejected.
Unknown keys ignored. JSON is limited to 1000000 characters.
Failures: invalid/missing input or I/O prints an error to stderr and exits 2.
Network: none; Python standard library only; imports have no I/O effects.
Limits: Below threshold unchanged; above it sign(x)*(threshold+(abs(x)-threshold)/ratio). Positive threshold <=1000000, ratio 1..1000. Linear amplitude law, NOT a dB compressor, envelope follower, limiter, mu-law or tanh; no attack/release or makeup gain.
Tests: python3 skills/bijli/static_compressor.py --test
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
    threshold = number(d.get("threshold"), "threshold", 0.000001, 1000000)
    ratio = number(d.get("ratio"), "ratio", 1, 1000)
    return {"samples": [v if abs(v) <= threshold else math.copysign(threshold + (abs(v)-threshold)/ratio, v) for v in x]}


class Tests(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(process({"samples": [0.5, 2, -2], "threshold": 1, "ratio": 2})["samples"], [0.5, 1.5, -1.5])

    def test_messy(self):
        self.assertEqual(process({"samples": [], "threshold": 1, "ratio": 2})["samples"], [])
        self.assertEqual(process({"samples": [-3, 0, 3], "threshold": 1, "ratio": 1})["samples"], [-3, 0, 3])

    def test_adhura(self):
        for bad in [None, {}, {"samples": [True]}, {"samples": ["1"]}, {"samples": [float("nan")]}, {"samples": [1000001]}, {"samples": [0] * 2049}, {"samples": [1], "threshold": 0, "ratio": 2}]:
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
