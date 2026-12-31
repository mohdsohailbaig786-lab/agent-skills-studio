"""Inspect a saved WATCH v1 state for nested roots and shared snapshot files.
Usage: python3 skills/toofan/watch_root_overlap.py < saved-watch-state.json
Input: {"version":1,"watches":{"/demo":{"snapshot":{"/demo/a":[1,2]}},
                               "/demo/a":{"snapshot":{"/demo/a":[1,2]}}}}
Only normalized absolute POSIX paths. Purely lexical, no symlink/filesystem access.
Nested roots are potential overlap, shared keys evidence only in supplied snapshots.
Patterns, metadata, commands and history are ignored, NEVER executed or modified.
Does not prove live overlap or duplicate hook execution. stdlib, offline. --test.
"""
import copy
import json
import sys


def _path(value):
    if not isinstance(value, str) or not value.startswith("/") or len(value) > 4000:
        raise ValueError("absolute POSIX path required")
    if any(ord(c) < 32 or ord(c) == 127 for c in value) or "\\" in value:
        raise ValueError("control/backslash rejected")
    if value != "/" and any(p in ("", ".", "..") for p in value.split("/")[1:]):
        raise ValueError("normalized path required (no trailing slash, dot or empty components)")
    return value


def _inside(root, path):
    return path == root or root == "/" or path.startswith(root + "/")


def analyze(data):
    if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
        raise ValueError("WATCH version 1 state required")
    watches = data.get("watches")
    if not isinstance(watches, dict) or len(watches) > 200:
        raise ValueError("watches object up to 200 roots required")
    owners = {}
    total = 0
    for root, entry in watches.items():
        _path(root)
        if not isinstance(entry, dict) or not isinstance(entry.get("snapshot"), dict):
            raise ValueError("snapshot object required for every root")
        snapshot = entry["snapshot"]
        total += len(snapshot)
        if len(snapshot) > 10000 or total > 50000:
            raise ValueError("snapshot limits: 10000 per root, 50000 total")
        for path in snapshot:
            _path(path)
            if not _inside(root, path):
                raise ValueError("snapshot path outside root")
            owners.setdefault(path, []).append(root)
    roots = sorted(watches)
    pairs = []
    for i, left in enumerate(roots):
        for right in roots[i + 1:]:
            if _inside(left, right):
                ancestor, descendant = left, right
            elif _inside(right, left):
                ancestor, descendant = right, left
            else:
                continue
            shared = sorted(set(watches[left]["snapshot"]) & set(watches[right]["snapshot"]))
            pairs.append({"ancestor": ancestor, "descendant": descendant, "shared_files": shared})
    shared = [{"path": path, "roots": sorted(roots)} for path, roots in sorted(owners.items()) if len(roots) > 1]
    return {"watched_roots": len(watches), "nested_pairs": pairs, "shared_files": shared,
            "unique_snapshot_files": len(owners)}


def selftest():
    def entry(*paths):
        return {"snapshot": {p: [1, 2] for p in paths}, "on_change": ["not-executed"]}
    d = {"version": 1, "watches": {"/demo": entry("/demo/a", "/demo/sub/b"),
         "/demo/sub": entry("/demo/sub/b"), "/demo/a": entry("/demo/a"), "/demolition": entry()}}
    old = copy.deepcopy(d)
    r = analyze(d)
    assert len(r["nested_pairs"]) == 2 and d == old
    assert r["unique_snapshot_files"] == 2
    assert r["shared_files"] == [
        {"path": "/demo/a", "roots": ["/demo", "/demo/a"]},
        {"path": "/demo/sub/b", "roots": ["/demo", "/demo/sub"]}]
    assert analyze({"version": 1, "watches": {}})["nested_pairs"] == []
    p = analyze({"version": 1, "watches": {"/": entry(), "/a": entry(), "/ab": entry()}})
    assert len(p["nested_pairs"]) == 2 and p["shared_files"] == []
    for path in ["relative", "//host/a", "/a/../b", "/a/./b", "/a/", "/a//b", "/a\\b", "/a\n"]:
        try:
            _path(path)
        except ValueError:
            pass
        else:
            raise AssertionError(path)
    for bad in [{}, {"version": True, "watches": {}}, {"version": 1, "watches": []},
                {"version": 1, "watches": {"/a": {}}},
                {"version": 1, "watches": {"/a": entry("/ab/c")}}]:
        try:
            analyze(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(bad)
    print("watch_root_overlap selftest PASS")
    return True


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    try:
        if sys.argv[1:]:
            raise ValueError("use stdin JSON or --test")
        raw = sys.stdin.read(2000001)
        if len(raw) > 2000000:
            raise ValueError("input too large")
        print(json.dumps(analyze(json.loads(raw)), ensure_ascii=False))
        return 0
    except (ValueError, TypeError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
