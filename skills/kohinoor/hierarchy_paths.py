"""Expand explicit single-parent records into root-to-node ID paths.

Usage: echo '{"nodes":[{"id":"a","parent":null}]}' | python3 skills/kohinoor/hierarchy_paths.py
Input: the JSON object shown; output: JSON list on stdout.
Failure: invalid/incomplete JSON or required fields -> stderr and exit 2.
Network: none; standard library only. No writes or import-time operations.
Exact nonempty string IDs; null denotes a root. Reject duplicates, unknown parents and cycles. No dependency scheduling or filesystem access.
Run offline tests: python3 skills/kohinoor/hierarchy_paths.py --test
"""
import json
import sys


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get("nodes"), list):
        raise ValueError("nodes list required")
    parents = {}
    for node in data["nodes"]:
        if not isinstance(node, dict) or "parent" not in node:
            raise ValueError("each node needs id and parent")
        key, parent = node.get("id"), node["parent"]
        if not isinstance(key, str) or not key.strip() or key in parents:
            raise ValueError("unique nonblank string id required")
        if parent is not None and (not isinstance(parent, str) or not parent.strip()):
            raise ValueError("parent must be null or nonblank string")
        parents[key] = parent
    paths = []
    for key in parents:
        chain, seen, current = [], set(), key
        while current is not None:
            if current not in parents or current in seen:
                raise ValueError("unknown parent or cycle")
            seen.add(current)
            chain.append(current)
            current = parents[current]
        paths.append({"id": key, "path": chain[::-1]})
    return paths


def selftest():
    def rejects(value):
        try:
            run(value)
        except ValueError:
            return
        raise AssertionError("invalid input accepted")

    # Normal, messy, and incomplete input (all deterministic and offline).
    assert run({"nodes":[{"id":"a","parent":None},{"id":"b","parent":"a"}]}) == [{"id":"a","path":["a"]},{"id":"b","path":["a","b"]}]
    assert run({"nodes":[{"id":" child ","parent":"root"},{"id":"root","parent":None}]}) == [{"id":" child ","path":["root"," child "]},{"id":"root","path":["root"]}]
    rejects({"nodes":[{"id":"a"}]})
    rejects(None)
    for bad in ({"nodes":[{"id":"a","parent":"x"}]}, {"nodes":[{"id":"a","parent":"a"}]}):
        rejects(bad)
    print("PASS hierarchy_paths")


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    if sys.argv[1:]:
        print("usage: stdin JSON or --test", file=sys.stderr)
        return 2
    try:
        result = run(json.load(sys.stdin))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        return 0
    except (ValueError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
  
