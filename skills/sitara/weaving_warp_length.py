"""Budget warp length from finished length and a combined allowance in the same units.
Usage: python3 weaving_warp_length.py --data '{"length":10,"allowance":2}'
Inputs: JSON object with positive finite length and allowance (numbers or numeric strings).
Output: JSON number. Bad input exits 2. Network: none.
"""
import argparse
import json
import math


def compute(data):
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    values = []
    for key in ("length", "allowance"):
        value = data.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float, str)):
            raise ValueError(f"invalid {key}")
        value = float(value)
        if not math.isfinite(value) or not 1e-9 <= value <= 1e9:
            raise ValueError(f"out-of-range {key}")
        values.append(value)
    a, b = values
    return a+b


def selftest():
    normal = compute({"length": 10, "allowance": 2})
    assert math.isclose(normal, 12)
    messy = compute({"length": " 10 ", "allowance": " 2.0 "})
    assert math.isclose(messy, 12)
    def adhura():
        try:
            compute({"length": 10})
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
