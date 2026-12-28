"""Estimate a perfect-bound book block spine from page count and measured paper caliper.
Usage: python3 skills/sitara/book_spine_bulk.py --data '{"pages":200,"caliper_mm":0.1,"glue_mm":0.5}'
Tests: python3 skills/sitara/book_spine_bulk.py --test
Inputs: JSON object with pages, caliper_mm, glue_mm; finite nonnegative numbers
or whitespace-padded numeric strings, bounded at 1000000; booleans refused.
Outputs: JSON planning measurements on stdout. Text block plus supplied glue allowance only; no covers, signatures or binder certification.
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
    for key in ["pages","caliper_mm","glue_mm"]:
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
    pages, caliper, glue = v
    if pages != int(pages) or int(pages) % 2 or caliper <= 0:
        raise ValueError("even page count and positive caliper required")
    return {"leaves": int(pages) // 2, "spine_mm": pages / 2 * caliper + glue}


def selftest():
    def normal():
        r = plan(json.loads('{"pages":200,"caliper_mm":0.1,"glue_mm":0.5}'))
        assert r["leaves"] == 100 and math.isclose(r["spine_mm"], 10.5)

    def messy():
        data = json.loads('{"pages":200,"caliper_mm":0.1,"glue_mm":0.5}')
        padded = {k: "  " + str(v) + "  " for k, v in data.items()}
        assert plan(padded) == plan(data)

    def adhura():
        for bad in ({}, [], {"pages": True}, dict.fromkeys(["pages","caliper_mm","glue_mm"], "NaN")):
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
