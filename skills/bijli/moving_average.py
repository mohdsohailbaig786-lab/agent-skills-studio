"""Apply a causal trailing-window boxcar smoother to mono samples.
Usage: python3 skills/bijli/moving_average.py input.json
Example JSON: {"samples": [0.5, -0.5], "window": 2}
Tests: python3 skills/bijli/moving_average.py --test
Inputs: JSON object; samples is a list (0..100000) of finite numbers,
absolute value <=1000000; booleans and numeric strings are rejected.
Required window: integer 1..100000. Startup divides by available samples; no padding. Not a production anti-alias filter.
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
    window = data.get("window")
    if type(window) is not int or not 1 <= window <= 100000:
        raise ValueError("window must be integer 1..100000")
    total = 0.0
    out = []
    for i, x in enumerate(samples):
        total += x
        if i >= window:
            total -= samples[i - window]
        out.append(total / min(i + 1, window))
    return out


def selftest():
    # Normal: hand-computed reference.
    assert process({"samples": [1, 3, 5], "window": 2}) == [1, 2, 4]
    # Messy/edge: signed, over-unit or boundary data; empty clip.
    assert process({"samples": [-2, 2], "window": 9}) == [-2, 0]
    assert process({"samples": [], "window": 2}) == []
    # Adhura/failure: incomplete, wrong type and nonfinite values.
    for bad in ({}, None, {"samples": [float("nan")]},
                {"samples": [float("inf")]}, {"samples": [1], "window": True}):
        try:
            process(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")
    print("moving_average: normal, messy, adhura PASS")


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    if len(sys.argv) != 2:
        print("usage: moving_average.py input.json | --test", file=sys.stderr)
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
  
