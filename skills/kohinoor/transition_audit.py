"""Audit explicit status histories against supplied allowed directed transitions.

Usage: echo '{"allowed":[["open","done"]],"history":["open","done"]}' | python3 skills/kohinoor/transition_audit.py
Input: the JSON object shown; output: JSON list on stdout.
Failure: invalid/incomplete JSON or required fields -> stderr and exit 2.
Network: none; standard library only. No writes or import-time operations.
Exact case-sensitive nonblank labels; repeated states need an explicit self-edge. Reports disallowed steps, never changes records or approves real work.
Run offline tests: python3 skills/kohinoor/transition_audit.py --test
"""
import json
import sys


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get("allowed"), list) or not isinstance(data.get("history"), list):
        raise ValueError("allowed and history lists required")
    def label(value):
        return isinstance(value, str) and bool(value.strip())
    edges = set()
    for edge in data["allowed"]:
        if not isinstance(edge, list) or len(edge) != 2 or not all(label(v) for v in edge):
            raise ValueError("allowed edges need two nonblank strings")
        edges.add(tuple(edge))
    history = data["history"]
    if not all(label(v) for v in history):
        raise ValueError("history needs nonblank strings")
    return [{"index": i, "from": history[i-1], "to": history[i],
             "allowed": (history[i-1], history[i]) in edges}
            for i in range(1, len(history))]


def selftest():
    def rejects(value):
        try:
            run(value)
        except ValueError:
            return
        raise AssertionError("invalid input accepted")

    # Normal, messy, and incomplete input (all deterministic and offline).
    assert run({"allowed":[["open","done"]],"history":["open","done"]}) == [{"index":1,"from":"open","to":"done","allowed":True}]
    assert run({"allowed":[["a","b"],["a","b"]],"history":["a","a","b","B"]}) == [{"index":1,"from":"a","to":"a","allowed":False},{"index":2,"from":"a","to":"b","allowed":True},{"index":3,"from":"b","to":"B","allowed":False}]
    rejects({"allowed":[]})
    rejects(None)
    assert run({"allowed": [], "history": []}) == []
    print("PASS transition_audit")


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
  
