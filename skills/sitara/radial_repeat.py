"""Plan motif centers and tangent rotations around a circle; outputs coordinates only, never draws or reads images.
Usage: python3 skills/sitara/radial_repeat.py --data '{"cx":100,"cy":100,"radius":50,"count":4,"start_deg":0}'
Input: JSON object shown above; numeric strings may have outer whitespace.
Output: JSON on stdout; dimensions use the units named in the keys.
Failure: missing, malformed, non-finite or out-of-range input exits 2 with a short stderr message.
Network: none; Python standard library only. Imports have no side effects.
Self-test: python3 skills/sitara/radial_repeat.py --test (normal, messy, adhura).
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
    cx = number(data, "cx", -100000, 100000)
    cy = number(data, "cy", -100000, 100000)
    radius = number(data, "radius", 0, 100000)
    count = integer(data, "count", 1, 360)
    start = number(data, "start_deg", -36000, 36000)
    motifs = []
    for i in range(count):
        angle = (start + 360 * i / count) % 360
        rad = math.radians(angle)
        motifs.append({"x": round(cx + radius * math.cos(rad), 6),
                       "y": round(cy + radius * math.sin(rad), 6),
                       "rotation_deg": round((angle + 90) % 360, 6)})
    return {"motifs": motifs, "coordinates": "y-down; angles clockwise from right"}


def selftest():
    def normal():
        assert run({"cx":0,"cy":0,"radius":10,"count":4,"start_deg":0})["motifs"][1] == {"x":0,"y":10,"rotation_deg":180}
    def messy():
        assert run({"cx":" 2 ","cy":" 3 ","radius":" 0 ","count":" 1 ","start_deg":" -90 "})["motifs"] == [{"x":2,"y":3,"rotation_deg":0}]
    def adhura():
        try:
            run({"cx":0,"cy":0,"radius":1,"count":0,"start_deg":0})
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
  
