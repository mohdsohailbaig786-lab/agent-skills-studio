"""Remove constant DC bias from normalized PCM sample arrays, without peak normalization.
Usage: python3 skills/bijli/dc_offset_remove.py input.json; --test runs offline tests.
Input JSON: {"samples": [0.2, 0.4, 0.6]}. Finite numbers in [-1,1],
1..1000000 samples. Output JSON: removed mean and centered samples (may exceed
[-1,1]); clip count is reported, never silently clipped. Does not decode WAV.
Invalid/missing input exits 2; stdout only, no writes or overwrite. Stdlib only;
no network, services, keys or import-time work. Whole input is held in memory.
"""
import math


def run(data):
    samples = data["samples"]
    if not isinstance(samples, list) or not 1 <= len(samples) <= 1000000:
        raise ValueError("samples must be a nonempty bounded list")
    if any(type(x) not in (int, float) or not math.isfinite(x) or abs(x) > 1 for x in samples):
        raise ValueError("finite normalized PCM numbers required")
    bias = math.fsum(samples) / len(samples)
    out = [x - bias for x in samples]
    return {"removed_dc": bias, "samples": out, "over_range": sum(abs(x) > 1 for x in out)}


def selftest():
    # normal: known constant bias
    r = run({"samples": [0.25, 0.5, 0.75]})
    assert r == {"removed_dc": 0.5, "samples": [-0.25, 0.0, 0.25], "over_range": 0}
    # messy: preserve transients, report rather than hide over-range
    r = run({"samples": [-1, 1, 1]})
    assert r["over_range"] == 1 and abs(math.fsum(r["samples"])) < 1e-12
    # adhura/failure: empty, absent, NaN and string are not audio
    for bad in ({}, {"samples": []}, {"samples": [float("nan")]}, {"samples": ["1"]}):
        try:
            run(bad)
        except (KeyError, ValueError, TypeError):
            pass
        else:
            raise AssertionError("invalid input accepted")

if __name__ == "__main__":
    import argparse
    import json
    import sys
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", nargs="?", help="UTF-8 JSON file")
    p.add_argument("--test", action="store_true")
    args = p.parse_args()
    if args.test:
        selftest()
        print("PASS: normal, messy, adhura")
    elif not args.input:
        p.error("input JSON file required (or --test)")
    else:
        try:
            with open(args.input, encoding="utf-8-sig") as stream:
                result = run(json.load(stream))
            print(json.dumps(result, allow_nan=False, ensure_ascii=False))
        except (ValueError, TypeError, KeyError, OSError, OverflowError) as exc:
            p.exit(2, "error: " + str(exc) + "\n")
