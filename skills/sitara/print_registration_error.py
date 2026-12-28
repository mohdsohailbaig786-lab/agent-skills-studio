"""Calculate registration offset magnitude from two measured axis offsets in matching units.
Usage: python3 print_registration_error.py --data '{"offset_x":10,"offset_y":2}'
Inputs: JSON object with positive finite offset_x and offset_y (numbers or numeric strings).
Output: JSON number. Bad input exits 2. Network: none.
"""
import argparse
import json
import math


def compute(data):
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    values = []
    for key in ("offset_x", "offset_y"):
        value = data.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float, str)):
            raise ValueError(f"invalid {key}")
        value = float(value)
        if not math.isfinite(value) or not 1e-9 <= value <= 1e9:
            raise ValueError(f"out-of-range {key}")
        values.append(value)
    a, b = values
    return math.hypot(a,b)


def selftest():
    normal = compute({"offset_x": 10, "offset_y": 2})
    assert math.isclose(normal, math.sqrt(104))
    messy = compute({"offset_x": " 10 ", "offset_y": " 2.0 "})
    assert math.isclose(messy, math.sqrt(104))
    def adhura():
        try:
            compute({"offset_x": 10})
        except ValueError:
            return
        raise AssertionError("missing input accepted")
    adhura()
    print("PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--test", action="store_true")
    mode.add_argument("--data")
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        print(json.dumps(compute(json.loads(args.data)), allow_nan=False))
    except (ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
