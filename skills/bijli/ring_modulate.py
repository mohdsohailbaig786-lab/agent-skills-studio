"""Multiply input audio by a sinusoidal carrier for ring modulation.
Usage: python3 skills/bijli/ring_modulate.py input.json
Example JSON input: {"samples":[1,1,1],"sample_rate":8,"frequency":2}
Output: one JSON object on stdout, no files written.
Input: object with samples (0..2048 finite numbers, absolute value <=1000000)
and the controls in the example. Numeric strings and booleans are rejected.
Unknown keys ignored. JSON is limited to 1000000 characters.
Failures: invalid/missing input or I/O prints an error to stderr and exits 2.
Network: none; Python standard library only; imports have no I/O effects.
Limits: Carrier phase resets to zero for each block. No oscillator-only synthesis, oversampling or anti-alias filtering; sidebands may alias. Positive sample_rate <=384000; frequency 0..Nyquist.
Tests: python3 skills/bijli/ring_modulate.py --test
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
    rate = number(d.get("sample_rate"), "sample_rate", 1, 384000)
    freq = number(d.get("frequency"), "frequency", 0, rate / 2)
    return {"samples": [v * math.sin(2 * math.pi * freq * i / rate) for i, v in enumerate(x)]}


class Tests(unittest.TestCase):
    def test_normal(self):
        y = process({"samples": [1, 1, 1], "sample_rate": 8, "frequency": 2})["samples"]
        for a, b in zip(y, [0, 1, 0]):
            self.assertAlmostEqual(a, b)

    def test_messy(self):
        self.assertEqual(process({"samples": [], "sample_rate": 8, "frequency": 0})["samples"], [])
        self.assertEqual(process({"samples": [-2, 0.5], "sample_rate": 8, "frequency": 0})["samples"], [0, 0])

    def test_adhura(self):
        for bad in [None, {}, {"samples": [True]}, {"samples": ["1"]}, {"samples": [float("nan")]}, {"samples": [1000001]}, {"samples": [0] * 2049}, {"samples": [1], "sample_rate": 8, "frequency": 5}]:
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
