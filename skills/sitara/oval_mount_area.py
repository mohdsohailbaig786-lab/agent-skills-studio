"""Estimate exposed elliptical artwork area and remaining rectangular mount area.
Usage: python3 skills/sitara/oval_mount_area.py --data '{"board_w_mm":300,"board_h_mm":200,"oval_w_mm":200,"oval_h_mm":100}'
Tests: python3 skills/sitara/oval_mount_area.py --test
Inputs: JSON object with board_w_mm, board_h_mm, oval_w_mm, oval_h_mm; finite nonnegative numbers
or whitespace-padded numeric strings, bounded at 1000000; booleans refused.
Outputs: JSON planning measurements on stdout. Area accounting only; no rectangular mat-window positioning, bevel or toolpath.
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
    for key in ["board_w_mm","board_h_mm","oval_w_mm","oval_h_mm"]:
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
    w, h, ow, oh = v
    if min(v) <= 0 or ow > w or oh > h:
        raise ValueError("positive oval must fit board")
    area = math.pi * ow * oh / 4
    return {"opening_mm2": area, "remaining_mm2": w * h - area}


def selftest():
    def normal():
        r = plan(json.loads('{"board_w_mm":300,"board_h_mm":200,"oval_w_mm":200,"oval_h_mm":100}'))
        assert math.isclose(r["opening_mm2"], 5000 * math.pi) and math.isclose(r["remaining_mm2"], 60000 - 5000 * math.pi)

    def messy():
        data = json.loads('{"board_w_mm":300,"board_h_mm":200,"oval_w_mm":200,"oval_h_mm":100}')
        padded = {k: "  " + str(v) + "  " for k, v in data.items()}
        assert plan(padded) == plan(data)

    def adhura():
        for bad in ({}, [], {"board_w_mm": True}, dict.fromkeys(["board_w_mm","board_h_mm","oval_w_mm","oval_h_mm"], "NaN")):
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
