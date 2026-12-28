"""Invert mono polarity without changing sample order.
Usage: python3 skills/bijli/polarity_invert.py input.json
Example JSON: {"samples": [0.5, -0.5]}
Tests: python3 skills/bijli/polarity_invert.py --test
Inputs: JSON object; samples is a list (0..100000) of finite numbers,
absolute value <=1000000; booleans and numeric strings are rejected.
No phase rotation, DC removal, normalization or clipping.
Outputs: JSON object {"samples": [...]} on stdout, no files written.
Failures: missing/invalid inputs, malformed JSON or I/O errors print to
stderr and exit 2. Unknown keys ignored. No network or third-party packages.
Importing this module performs no I/O. Processing is in-memory, mono only.
"""
import json
import math
import sys


def control(data, key, low, high):
    value = data.get(key)
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(key + " must be a finite number in range")
    return float(value)


def process(data):
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    samples = data.get("samples")
    if not isinstance(samples, list) or len(samples) > 100000:
        raise ValueError("samples must be a list of at most 100000 numbers")
    for x in samples:
        if type(x) not in (int, float) or not -1000000 <= x <= 1000000:
            raise ValueError("samples must be finite bounded numbers")
    samples = [float(x) for x in samples]
    return [-x for x in samples]


def selftest():
    # Normal: hand-computed reference.
    assert process({"samples": [0.5, -1]}) == [-0.5, 1]
    # Messy/edge: signed, over-unit or boundary data; empty clip.
    assert process({"samples": [0, 2, -3]}) == [0, -2, 3]
    assert process({"samples": []}) == []
    # Adhura/failure: incomplete, wrong type and nonfinite values.
    for bad in ({}, None, {"samples": [float("nan")]},
                {"samples": [float("inf")]}, {"samples": [True]}):
        try:
            process(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")
    print("polarity_invert: normal, messy, adhura PASS")


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    if len(sys.argv) != 2:
        print("usage: polarity_invert.py input.json | --test", file=sys.stderr)
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8") as stream:
            data = json.load(stream)
        print(json.dumps({"samples": process(data)}, allow_nan=False))
    except (OSError, UnicodeError, ValueError, TypeError, OverflowError) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
