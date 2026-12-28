"""Track instantaneous-attack peaks with multiplicative per-sample decay. Required decay: finite number 0..1. Starts at zero; no tail. Not RMS/LUFS or a compressor.
Usage: python3 skills/bijli/peak_decay_envelope.py input.json
Example input: {"samples": [0.5, -0.5], "decay": 0.5}
Test: python3 skills/bijli/peak_decay_envelope.py --test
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
    k = data.get("decay")
    if type(k) not in (int, float) or not 0 <= k <= 1:
        raise ValueError("invalid decay")
    k = float(k)
    peak = 0.0
    out = []
    for x in samples:
        peak = max(abs(x), peak * k)
        out.append(peak)
    return out


def selftest():
    # Normal: hand-calculated reference.
    assert process({"samples": [-1, 0, 0], "decay": 0.5}) == [1, 0.5, 0.25]
    # Messy/edge: signed over-unit data and empty clip.
    assert process({"samples": [-2, 0, 1], "decay": 1}) == [2, 2, 2]
    assert process({"samples": [], "decay": 0.5}) == []
    # Adhura/failure: missing control, invalid samples and control.
    for bad in ({}, None, {"samples": [1]},
                {"samples": [True], "decay": 0.5},
                {"samples": [float("nan")], "decay": 0.5},
                {"samples": [1], "decay": -1},
                {"samples": [1], "decay": float("inf")}):
        try:
            process(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")
    print("peak_decay_envelope: normal, messy, adhura PASS")


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    if len(sys.argv) != 2:
        print("usage: peak_decay_envelope.py input.json | --test", file=sys.stderr)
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
  
