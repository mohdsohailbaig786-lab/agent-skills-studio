"""Interpolate a scalar exactly between tabulated rational knots; no extrapolation.
Usage: python3 skills/parwaaz/piecewise_linear.py '{"points":[[0,0],[2,3]],"x":1}'
Input: 2..1000 [x,y] pairs and query x; values are integers or <=80-character
rational/decimal strings (not floats or booleans). Unsorted knots are sorted.
Output: reduced rational string. Duplicate x, out-of-range query, missing or
invalid values raise ValueError; CLI exits 2. No network/files/import effects;
standard library only. Run --test for normal, messy, adhura cases.
"""
from fractions import Fraction


def rational(value):
    if type(value) is int:
        if value.bit_length() > 256:
            raise ValueError("integer too large")
    elif not isinstance(value, str) or not 1 <= len(value) <= 80:
        raise ValueError("expected integer or short rational string")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid rational") from exc


def solve(data):
    rows = data.get("points")
    if not isinstance(rows, list) or not 2 <= len(rows) <= 1000:
        raise ValueError("2..1000 points required")
    points = []
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("each point needs x and y")
        points.append(tuple(rational(v) for v in row))
    points.sort()
    if any(a[0] == b[0] for a, b in zip(points, points[1:])):
        raise ValueError("duplicate x")
    x = rational(data.get("x"))
    if not points[0][0] <= x <= points[-1][0]:
        raise ValueError("extrapolation refused")
    for (a, u), (b, v) in zip(points, points[1:]):
        if a <= x <= b:
            return str(u + (v-u) * (x-a) / (b-a))


def selftest():
    assert solve({"points": [[0, 0], [2, 3]], "x": 1}) == "3/2"  # normal
    assert solve({"points": [[2, "3"], [0, " 0 "], [1, "1/2"]], "x": "1"}) == "1/2"  # messy
    for bad in ({"points": [[0, 0], [1, 2]]}, {"points": [[0, 0], [0, 1]], "x": 0}, {"points": [[0, 0], [1, 2]], "x": 2}):  # adhura
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")


if __name__ == "__main__":
    import json
    import sys
    if sys.argv[1:] == ["--test"]:
        selftest()
        print("PASS: normal, messy, adhura")
    else:
        try:
            if len(sys.argv) != 2:
                raise ValueError("expected one JSON object or --test")
            data = json.loads(sys.argv[1])
            if not isinstance(data, dict):
                raise ValueError("expected JSON object")
            print(json.dumps(solve(data), allow_nan=False))
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            print("error: " + str(exc), file=sys.stderr)
            sys.exit(2)
          
