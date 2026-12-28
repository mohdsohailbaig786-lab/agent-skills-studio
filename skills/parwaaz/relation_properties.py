"""Check reflexive, symmetric, antisymmetric and transitive finite relations.
Usage: python3 skills/parwaaz/relation_properties.py '{"nodes":["a","b"],"pairs":[["a","b"]]}'
Input: up to 50 distinct string nodes and up to 2500 two-node pairs.
Output: four boolean properties, evaluated only on the supplied node universe.
Empty universe is allowed (all four true); repeated pairs are deduplicated.
Missing fields, unknown endpoints, malformed pairs raise ValueError; CLI exits 2.
Offline stdlib; no files/network/import effects. Complexity O(number of pairs squared).
Tests: python3 skills/parwaaz/relation_properties.py --test.
"""
def solve(data):
    nodes, pairs = data.get("nodes"), data.get("pairs")
    if not isinstance(nodes, list) or len(nodes) > 50 or any(not isinstance(n, str) for n in nodes):
        raise ValueError("nodes must be at most 50 strings")
    universe = set(nodes)
    if len(universe) != len(nodes) or not isinstance(pairs, list) or len(pairs) > 2500:
        raise ValueError("unique nodes and at most 2500 pairs required")
    relation = set()
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2 or any(not isinstance(n, str) or n not in universe for n in pair):
            raise ValueError("pair needs two known nodes")
        relation.add(tuple(pair))
    return {
        "reflexive": all((n, n) in relation for n in nodes),
        "symmetric": all((b, a) in relation for a, b in relation),
        "antisymmetric": all(a == b or (b, a) not in relation for a, b in relation),
        "transitive": all((a, c) in relation for a, b in relation for x, c in relation if b == x),
    }


def selftest():
    assert solve({"nodes": ["a", "b"], "pairs": [["a", "a"], ["b", "b"], ["a", "b"]]}) == {"reflexive": True, "symmetric": False, "antisymmetric": True, "transitive": True}  # normal
    assert solve({"nodes": ["a", "b", "c"], "pairs": [["a", "b"], ["a", "b"], ["b", "c"]]})["transitive"] is False and all(solve({"nodes": [], "pairs": []}).values())  # messy
    for bad in ({"nodes": []}, {"nodes": ["a"], "pairs": [["a"]]}, {"nodes": ["a"], "pairs": [["a", "b"]]}):  # adhura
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
          
