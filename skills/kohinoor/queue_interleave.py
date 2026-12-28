"""Interleave supplied queues fairly in deterministic round-robin order.

Usage: echo '{"queues":[["a","b"],["c"]]}' | python3 skills/kohinoor/queue_interleave.py
Input: the JSON object shown; output: JSON list on stdout.
Failure: invalid/incomplete JSON or required fields -> stderr and exit 2.
Network: none; standard library only. No writes or import-time operations.
Positional queues preserve values and order; empty queues are allowed. No task execution, weights, priority inference, persistence or scheduling.
Run offline tests: python3 skills/kohinoor/queue_interleave.py --test
"""
import json
import sys


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get("queues"), list):
        raise ValueError("queues list required")
    queues = data["queues"]
    if any(not isinstance(q, list) for q in queues):
        raise ValueError("each queue must be a list")
    result = []
    for index in range(max((len(q) for q in queues), default=0)):
        for queue in queues:
            if index < len(queue):
                result.append(queue[index])
    return result


def selftest():
    def rejects(value):
        try:
            run(value)
        except ValueError:
            return
        raise AssertionError("invalid input accepted")

    # Normal, messy, and incomplete input (all deterministic and offline).
    assert run({"queues":[["a","b"],["c"]]}) == ["a","c","b"]
    assert run({"queues":[[],[None," x "],[{"n":1}]]}) == [None,{"n":1}," x "]
    rejects({"queues":[[],None]})
    rejects(None)
    assert run({"queues": []}) == []
    print("PASS queue_interleave")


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
    
