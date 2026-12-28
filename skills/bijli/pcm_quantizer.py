"""Quantize normalized samples into signed PCM integers with clipping accounting.
Usage: python3 skills/bijli/pcm_quantizer.py input.json; --test runs selftests.
Input JSON: {"bits":16,"samples":[-1,0,1]}. bits is 8,16,24 or 32;
1..1000000 finite numeric samples. Output JSON integers and clipped count.
Map x to round(x*2**(bits-1)), then saturate to signed range. Python round
uses ties-to-even. clipped counts only input outside [-1,1], not endpoint +1.
No dither, noise shaping, WAV encoding, file writes or network. Stdlib-only.
Missing/invalid input exits 2; usage/import has no side effects. In-memory only.
"""
import math


def run(data):
    bits, samples = data["bits"], data["samples"]
    if type(bits) is not int or bits not in (8, 16, 24, 32):
        raise ValueError("bits must be 8, 16, 24 or 32")
    if not isinstance(samples, list) or not 1 <= len(samples) <= 1000000:
        raise ValueError("nonempty bounded samples list required")
    scale = 1 << (bits - 1)
    out, clipped = [], 0
    for x in samples:
        if type(x) not in (int, float) or not math.isfinite(x):
            raise ValueError("finite numeric sample required")
        clipped += abs(x) > 1
        out.append(max(-scale, min(scale - 1, round(max(-1, min(1, x)) * scale))))
    return {"bits": bits, "samples": out, "clipped": clipped}


def selftest():
    # normal: asymmetric signed PCM endpoints
    assert run({"bits": 16, "samples": [-1, 0, 1]}) == {"bits": 16, "samples": [-32768, 0, 32767], "clipped": 0}
    # messy: over-range and half-LSB tie handling
    r = run({"bits": 8, "samples": [-2, 2, 0.5/128, 1.5/128]})
    assert r["samples"] == [-128, 127, 0, 2] and r["clipped"] == 2
    # adhura: missing bits, bad bit depth, nonnumeric and empty samples
    for bad in ({"samples": [0]}, {"bits": 12, "samples": [0]}, {"bits": 16, "samples": [None]}, {"bits": 8, "samples": []}):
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
