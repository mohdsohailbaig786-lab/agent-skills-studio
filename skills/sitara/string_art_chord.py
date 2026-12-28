"""Calculate a single string-art chord and minor central angle on an equally pinned circular board.
Usage: python3 skills/sitara/string_art_chord.py --data '{"radius_mm":100,"pins":12,"skip":3}'
Tests: python3 skills/sitara/string_art_chord.py --test
Inputs: JSON object with radius_mm, pins, skip; finite nonnegative numbers
or whitespace-padded numeric strings, bounded at 1000000; booleans refused.
Outputs: JSON planning measurements on stdout. One chord only; no nail allowances, full pattern generation or thread routing.
Failure: malformed, missing or invalid input exits 2; failed tests exit nonzero.
Network: none. Standard library only; no file I/O or import-time actions.
"""
import argparse
import json
import math


def plan(data):
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")
    v = []
    for key in ["radius_mm","pins","skip"]:
        raw = data.get(key)
        if isinstance(raw, bool) or not isinstance(raw, (int, float, str)):
            raise ValueError("missing or invalid " + key)
        try:
            number = float(raw)
        except (ValueError, OverflowError):
            raise ValueError("invalid " + key) from None
        if not math.isfinite(number) or not 0 <= number <= 1000000:
            raise ValueError("out of range " + key)
        v.append(number)
    radius, pins, skip = v
    if radius <= 0 or pins != int(pins) or not 3 <= pins <= 10000 or skip != int(skip) or not 0 < skip < pins:
        raise ValueError("invalid board or pin step")
    step = min(skip, pins - skip)
    angle = 2 * math.pi * step / pins
    return {"minor_angle_deg": math.degrees(angle), "chord_mm": 2 * radius * math.sin(angle / 2)}


def selftest():
    def normal():
        r = plan(json.loads('{"radius_mm":100,"pins":12,"skip":3}'))
        assert math.isclose(r["minor_angle_deg"], 90) and math.isclose(r["chord_mm"], math.sqrt(20000))

    def messy():
        data = json.loads('{"radius_mm":100,"pins":12,"skip":3}')
        padded = {k: "  " + str(v) + "  " for k, v in data.items()}
        assert plan(padded) == plan(data)

    def adhura():
        for bad in ({}, [], {"radius_mm": True}, dict.fromkeys(["radius_mm","pins","skip"], "NaN")):
            try:
                plan(bad)
            except ValueError:
                pass
            else:
                raise AssertionError("invalid input accepted")

    for case in (normal, messy, adhura):
        case()
    print("PASS: normal, messy, adhura")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--data")
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        try:
            print(json.dumps(plan(json.loads(args.data)), allow_nan=False, sort_keys=True))
        except (ValueError, TypeError, OverflowError) as exc:
            parser.error(str(exc))
