"""Calculate ideal macro bellows exposure compensation from extension and focal length.
Usage: python3 skills/sitara/macro_bellows.py --data '{"extension_mm":100,"focal_mm":50}'
Tests: python3 skills/sitara/macro_bellows.py --test
Inputs: JSON object with extension_mm, focal_mm; finite nonnegative numbers
or whitespace-padded numeric strings, bounded at 1000000; booleans refused.
Outputs: JSON planning measurements on stdout. Ideal symmetric thin lens; no TTL metering, pupil correction or camera control.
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
    for key in ["extension_mm","focal_mm"]:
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
    extension, focal = v
    if focal <= 0 or extension < focal:
        raise ValueError("extension must be at least positive focal length")
    factor = (extension / focal) ** 2
    return {"exposure_factor": factor, "stops": math.log2(factor)}


def selftest():
    def normal():
        r = plan(json.loads('{"extension_mm":100,"focal_mm":50}'))
        assert r["exposure_factor"] == 4 and r["stops"] == 2

    def messy():
        data = json.loads('{"extension_mm":100,"focal_mm":50}')
        padded = {k: "  " + str(v) + "  " for k, v in data.items()}
        assert plan(padded) == plan(data)

    def adhura():
        for bad in ({}, [], {"extension_mm": True}, dict.fromkeys(["extension_mm","focal_mm"], "NaN")):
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
