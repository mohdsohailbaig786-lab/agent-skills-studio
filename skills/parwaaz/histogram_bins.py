"""Count finite measurements into explicit numeric bins without estimating edges.
Usage: python3 skills/parwaaz/histogram_bins.py '{"values":[0,1,2],"edges":[0,1,2]}'
Inputs: numeric lists, values <=10000, 2..1001 strictly increasing finite edges.
Output: counts, underflow, overflow. Bins are [left,right), except the last bin
includes its right edge. Booleans/nonfinite/missing fields raise ValueError;
CLI errors exit 2. Empty values allowed. Offline stdlib, no files/network or
import side effects. Run --test for normal, messy and adhura tests.
"""
from bisect import bisect_right
from math import isfinite


def solve(data):
    values, edges = data.get("values"), data.get("edges")
    if not isinstance(values, list) or not isinstance(edges, list) or len(values) > 10000 or not 2 <= len(edges) <= 1001:
        raise ValueError("values/edges lists required within size limits")
    if any(type(x) not in (int, float) or not isfinite(x) for x in values + edges):
        raise ValueError("finite real numbers required")
    if any(a >= b for a, b in zip(edges, edges[1:])):
        raise ValueError("edges must strictly increase")
    counts, under, over = [0] * (len(edges)-1), 0, 0
    for x in values:
        if x < edges[0]:
            under += 1
        elif x > edges[-1]:
            over += 1
        else:
            counts[min(bisect_right(edges, x)-1, len(counts)-1)] += 1
    return {"counts": counts, "underflow": under, "overflow": over}


def selftest():
    assert solve({"values": [0, 1, 2], "edges": [0, 1, 2]}) == {"counts": [1, 2], "underflow": 0, "overflow": 0}  # normal
    assert solve({"values": [4, -2, 1, 1], "edges": [0, 2]}) == {"counts": [2], "underflow": 1, "overflow": 1} and solve({"values": [], "edges": [0, 1]})["counts"] == [0]  # messy
    for bad in ({"values": []}, {"values": [float("nan")], "edges": [0, 1]}, {"values": [], "edges": [1, 1]}):  # adhura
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
          
