"""Plan Aida fabric size from stitch counts, holes per inch and framing margin.
Usage: python3 skills/sitara/cross_stitch_canvas.py --data '{"stitches_x":140,"stitches_y":70,"count":14,"margin_mm":20}'
Tests: python3 skills/sitara/cross_stitch_canvas.py --test
Inputs: JSON object with stitches_x, stitches_y, count, margin_mm; finite nonnegative numbers
or whitespace-padded numeric strings, bounded at 1000000; booleans refused.
Outputs: JSON planning measurements on stdout. One stitch per fabric hole; no embroidery rendering or thread budget.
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
    for key in ["stitches_x","stitches_y","count","margin_mm"]:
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
    x, y, count, margin = v
    if x != int(x) or y != int(y) or count <= 0:
        raise ValueError("integer stitches and positive fabric count required")
    return {"width_mm": x / count * 25.4 + 2 * margin, "height_mm": y / count * 25.4 + 2 * margin}


def selftest():
    def normal():
        r = plan(json.loads('{"stitches_x":140,"stitches_y":70,"count":14,"margin_mm":20}'))
        assert math.isclose(r["width_mm"], 294) and math.isclose(r["height_mm"], 167)

    def messy():
        data = json.loads('{"stitches_x":140,"stitches_y":70,"count":14,"margin_mm":20}')
        padded = {k: "  " + str(v) + "  " for k, v in data.items()}
        assert plan(padded) == plan(data)

    def adhura():
        for bad in ({}, [], {"stitches_x": True}, dict.fromkeys(["stitches_x","stitches_y","count","margin_mm"], "NaN")):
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
