"""Build a two-way categorical frequency table with row and column totals.
Usage: python3 skills/parwaaz/contingency_counts.py '{"rows":[["red","yes"],["blue","no"]]}'
Input: JSON rows list of <=10000 pairs of strings, <=100 unique labels per axis.
Output: sorted row_labels, column_labels, counts matrix, row_totals, column_totals,
and total. Whitespace/empty strings are literal categories; no normalization or
statistical inference. Empty rows yields empty arrays and total 0. Missing or
malformed rows raise ValueError; CLI exits 2. Stdlib offline; no network/files
or import effects. Run --test for normal, messy and adhura cases.
"""
def solve(data):
    rows = data.get("rows")
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError("rows must be at most 10000 pairs")
    for pair in rows:
        if not isinstance(pair, list) or len(pair) != 2 or any(not isinstance(v, str) for v in pair):
            raise ValueError("each row must contain two strings")
    left, right = sorted({r[0] for r in rows}), sorted({r[1] for r in rows})
    if len(left) > 100 or len(right) > 100:
        raise ValueError("at most 100 labels per axis")
    li, ri = {x: i for i, x in enumerate(left)}, {x: i for i, x in enumerate(right)}
    counts = [[0] * len(right) for _ in left]
    for a, b in rows:
        counts[li[a]][ri[b]] += 1
    return {"row_labels": left, "column_labels": right, "counts": counts,
            "row_totals": [sum(r) for r in counts],
            "column_totals": [sum(r[j] for r in counts) for j in range(len(right))],
            "total": len(rows)}


def selftest():
    result = solve({"rows": [["b", "x"], ["a", "y"], ["b", "x"]]})  # normal
    assert result == {"row_labels": ["a", "b"], "column_labels": ["x", "y"], "counts": [[0, 1], [2, 0]], "row_totals": [1, 2], "column_totals": [2, 1], "total": 3}
    assert solve({"rows": [["", " x "], [" ", "x"]]})["counts"] == [[1, 0], [0, 1]] and solve({"rows": []})["total"] == 0  # messy
    for bad in ({}, {"rows": [["a"]]}, {"rows": [["a", None]]}):  # adhura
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
          
