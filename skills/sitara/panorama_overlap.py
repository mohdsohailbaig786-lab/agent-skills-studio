"""Plan image count for a single-row panorama from angular field of view and overlap fraction.
Usage: python3 skills/sitara/panorama_overlap.py --data '{"sweep_deg":180,"frame_deg":60,"overlap":0.25}'
Tests: python3 skills/sitara/panorama_overlap.py --test
Inputs: JSON object with sweep_deg, frame_deg, overlap; finite nonnegative numbers
or whitespace-padded numeric strings, bounded at 1000000; booleans refused.
Outputs: JSON planning measurements on stdout. Angular planning only; no image stitching, lens distortion or nodal-point calibration.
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
    for key in ["sweep_deg","frame_deg","overlap"]:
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
    sweep, frame, overlap = v
    if not 0 < frame <= 180 or not 0 < sweep <= 360 or not 0 <= overlap < 0.95:
        raise ValueError("invalid angles or overlap")
    step = frame * (1 - overlap)
    n = max(1, math.ceil(max(0, sweep - frame) / step) + 1)
    return {"frames": n, "step_deg": step, "coverage_deg": frame + (n - 1) * step}


def selftest():
    def normal():
        r = plan(json.loads('{"sweep_deg":180,"frame_deg":60,"overlap":0.25}'))
        assert r["frames"] == 4 and r["step_deg"] == 45 and r["coverage_deg"] == 195

    def messy():
        data = json.loads('{"sweep_deg":180,"frame_deg":60,"overlap":0.25}')
        padded = {k: "  " + str(v) + "  " for k, v in data.items()}
        assert plan(padded) == plan(data)

    def adhura():
        for bad in ({}, [], {"sweep_deg": True}, dict.fromkeys(["sweep_deg","frame_deg","overlap"], "NaN")):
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
