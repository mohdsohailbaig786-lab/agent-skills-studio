"""Plan a bounded modular typography scale; no font measurement or text rendering.
Usage: python3 skills/sitara/type_scale.py --data '{"base":16,"ratio":1.25,"steps":4}'
Input: JSON object shown above; numeric strings may have outer whitespace.
Output: JSON on stdout; dimensions use the units named in the keys.
Failure: missing, malformed, non-finite or out-of-range input exits 2 with a short stderr message.
Network: none; Python standard library only. Imports have no side effects.
Self-test: python3 skills/sitara/type_scale.py --test (normal, messy, adhura).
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
    base = number(data, "base", 1, 1000)
    ratio = number(data, "ratio", 1.01, 3)
    steps = integer(data, "steps", 1, 12)
    return {"sizes_px": [round(base * ratio ** i, 4) for i in range(steps)]}


def selftest():
    def normal():
        assert run({"base": 16, "ratio": 1.5, "steps": 3}) == {"sizes_px": [16, 24, 36]}
    def messy():
        assert run({"base": " 12 ", "ratio": " 2 ", "steps": " 2 "})["sizes_px"] == [12, 24]
    def adhura():
        try:
            run({"base":16})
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
