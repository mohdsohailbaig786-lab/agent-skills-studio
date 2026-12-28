"""Compute geometric letter-height visual angle from viewing distance; not a guarantee of readability, accessibility or sign-code compliance.
Usage: python3 skills/sitara/sign_visual_angle.py --data '{"height_mm":50,"distance_m":10}'
Input: JSON object shown above; numeric strings may have outer whitespace.
Output: JSON on stdout; dimensions use the units named in the keys.
Failure: missing, malformed, non-finite or out-of-range input exits 2 with a short stderr message.
Network: none; Python standard library only. Imports have no side effects.
Self-test: python3 skills/sitara/sign_visual_angle.py --test (normal, messy, adhura).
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
    height = number(data, "height_mm", 0.1, 10000)
    distance = number(data, "distance_m", 0.1, 10000)
    angle = 2 * math.atan(height / (2000 * distance))
    return {"angle_arcminutes": round(math.degrees(angle) * 60, 6)}


def selftest():
    def normal():
        assert abs(run({"height_mm":50,"distance_m":10})["angle_arcminutes"] - 17.188698) < 0.00001
    def messy():
        assert run({"height_mm":" 50 ","distance_m":" 10 "}) == run({"height_mm":50,"distance_m":10})
    def adhura():
        try:
            run({"height_mm":50})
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
  
