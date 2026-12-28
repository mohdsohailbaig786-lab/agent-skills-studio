"""Estimate mean coverage and equivalent fully covered area for one supplied spot-ink mask; no RGB separation, ink-volume or cost prediction.
Usage: python3 skills/sitara/spot_ink_coverage.py --data '{"mask":[0,0.5,1],"area_cm2":90}'
Input: JSON object shown above; numeric strings may have outer whitespace.
Output: JSON on stdout; dimensions use the units named in the keys.
Failure: missing, malformed, non-finite or out-of-range input exits 2 with a short stderr message.
Network: none; Python standard library only. Imports have no side effects.
Self-test: python3 skills/sitara/spot_ink_coverage.py --test (normal, messy, adhura).
"""
import argparse
import json
import math
import sys


def number(data, key, low, high):
    raw = data[key]
    if isinstance(raw, bool) or not isinstance(raw, (str, int, float)):
        raise ValueError("number required: " + key)
    value = float(raw)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError("number out of range: " + key)
    return value


def integer(data, key, low, high):
    value = number(data, key, low, high)
    if not value.is_integer():
        raise ValueError("integer required: " + key)
    return int(value)


def run(data):
    if not isinstance(data, dict):
        raise ValueError("JSON object required")
    mask = data["mask"]
    if not isinstance(mask, list) or not 1 <= len(mask) <= 100000:
        raise ValueError("mask needs 1..100000 samples")
    values = [number({"sample": v}, "sample", 0, 1) for v in mask]
    area = number(data, "area_cm2", 0.001, 1000000)
    mean = math.fsum(values) / len(values)
    return {"coverage_percent": round(mean * 100, 6), "solid_area_cm2": round(mean * area, 6)}


def selftest():
    def normal():
        assert run({"mask":[0,0.5,1],"area_cm2":90}) == {"coverage_percent":50,"solid_area_cm2":45}
    def messy():
        assert run({"mask":[" 0 ","1.0"],"area_cm2":" 20 "})["solid_area_cm2"] == 10
    def adhura():
        try:
            run({"mask":[],"area_cm2":20})
        except (ValueError, KeyError, TypeError, AttributeError):
            return
        raise AssertionError("incomplete/invalid input accepted")
    for case in (normal, messy, adhura):
        case()
        print(case.__name__ + ": PASS")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--data", help="JSON object")
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    try:
        print(json.dumps(run(json.loads(args.data)), allow_nan=False))
        return 0
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
        print("Invalid or incomplete input; see --help for schema and limits.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
  
