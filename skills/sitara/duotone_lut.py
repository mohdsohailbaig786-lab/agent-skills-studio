"""Build an encoded-sRGB duotone lookup table; no image decoding or color-managed printing.
Usage: python3 skills/sitara/duotone_lut.py --data '{"dark":"#000000","light":"#ffffff","levels":3}'
Input: JSON object shown above; numeric strings may have outer whitespace.
Output: JSON on stdout; dimensions use the units named in the keys.
Failure: missing, malformed, non-finite or out-of-range input exits 2 with a short stderr message.
Network: none; Python standard library only. Imports have no side effects.
Self-test: python3 skills/sitara/duotone_lut.py --test (normal, messy, adhura).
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
    def color(key):
        value = data[key].strip().lstrip("#")
        if len(value) != 6 or any(c not in "0123456789abcdefABCDEF" for c in value):
            raise ValueError("six-digit RGB required")
        return [int(value[i:i + 2], 16) for i in (0, 2, 4)]
    dark, light = color("dark"), color("light")
    levels = integer(data, "levels", 2, 256)
    colors = [[int(a + (b - a) * i / (levels - 1) + 0.5) for a, b in zip(dark, light)] for i in range(levels)]
    return {"rgb": colors}


def selftest():
    def normal():
        assert run({"dark":"#000000", "light":"#ffffff", "levels":3})["rgb"] == [[0,0,0],[128,128,128],[255,255,255]]
    def messy():
        assert run({"dark":" aAbBcC ", "light":" #000000 ", "levels":" 2 "})["rgb"] == [[170,187,204],[0,0,0]]
    def adhura():
        try:
            run({"dark":"bad","levels":2})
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
  
