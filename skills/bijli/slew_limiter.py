"""Limit consecutive output changes; first sample passes unchanged. Required max_step: finite positive number <=1000000. Not a peak ceiling or compressor.
Usage: python3 skills/bijli/slew_limiter.py input.json
Example input: {"samples": [0.5, -0.5], "max_step": 0.5}
Test: python3 skills/bijli/slew_limiter.py --test
Inputs: object with samples list (<=100000 finite numbers, abs <=1000000)
and the required numeric control. Booleans and strings are rejected.
Output: JSON {"samples": [...]} on stdout; no files written.
Failures: invalid/missing inputs and I/O errors print stderr, exit 2.
Offline: standard library only; no network, secrets or import-time I/O.
Mono in-memory processing only; unknown keys are ignored.
"""
import json
import sys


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
    k = data.get("max_step")
    if type(k) not in (int, float) or not 0 <= k <= 1000000:
        raise ValueError("invalid max_step")
    k = float(k)
    if k == 0:
        raise ValueError("max_step must be positive")
    out = samples[:1]
    for x in samples[1:]:
        out.append(out[-1] + max(-k, min(k, x - out[-1])))
    return out


def selftest():
    # Normal: hand-calculated reference.
    assert process({"samples": [0, 2, -2], "max_step": 0.5}) == [0, 0.5, 0]
    # Messy/edge: signed over-unit data and empty clip.
    assert process({"samples": [-3, 3], "max_step": 1}) == [-3, -2]
    assert process({"samples": [], "max_step": 0.5}) == []
    # Adhura/failure: missing control, invalid samples and control.
    for bad in ({}, None, {"samples": [1]},
                {"samples": [True], "max_step": 0.5},
                {"samples": [float("nan")], "max_step": 0.5},
                {"samples": [1], "max_step": 0},
                {"samples": [1], "max_step": float("inf")}):
        try:
            process(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")
    print("slew_limiter: normal, messy, adhura PASS")


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    if len(sys.argv) != 2:
        print("usage: slew_limiter.py input.json | --test", file=sys.stderr)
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
  
