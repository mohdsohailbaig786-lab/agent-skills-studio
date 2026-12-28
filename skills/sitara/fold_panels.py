"""Plan three-panel roll-fold widths and crease positions in mm, left to right with tuck panel first; not printer imposition.
Usage: python3 skills/sitara/fold_panels.py --data '{"sheet_mm":300,"tuck_shorter_mm":3}'
Input: JSON object shown above; numeric strings may have outer whitespace.
Output: JSON on stdout; dimensions use the units named in the keys.
Failure: missing, malformed, non-finite or out-of-range input exits 2 with a short stderr message.
Network: none; Python standard library only. Imports have no side effects.
Self-test: python3 skills/sitara/fold_panels.py --test (normal, messy, adhura).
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
    width = number(data, "sheet_mm", 10, 10000)
    delta = number(data, "tuck_shorter_mm", 0, 100)
    panel = (width + delta) / 3
    tuck = panel - delta
    if tuck <= 0:
        raise ValueError("tuck compensation consumes sheet")
    return {"panels_mm": [round(tuck, 6), round(panel, 6), round(panel, 6)],
            "creases_mm": [round(tuck, 6), round(tuck + panel, 6)]}


def selftest():
    def normal():
        assert run({"sheet_mm":300,"tuck_shorter_mm":3}) == {"panels_mm":[98,101,101],"creases_mm":[98,199]}
    def messy():
        assert run({"sheet_mm":" 300 ","tuck_shorter_mm":" 0 "})["panels_mm"] == [100,100,100]
    def adhura():
        try:
            run({"sheet_mm":10,"tuck_shorter_mm":10})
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
  
