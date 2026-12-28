"""Merge overlapping closed integer ranges in a supplied archival index.

Usage: echo '{"intervals":[[1,4],[3,7]]}' | python3 skills/kohinoor/interval_coalesce.py
Input: the JSON object shown; output: JSON list on stdout.
Failure: invalid/incomplete JSON or required fields -> stderr and exit 2.
Network: none; standard library only. No writes or import-time operations.
Closed integer ranges only; booleans rejected. Adjacent but nonoverlapping ranges stay separate. No dates, retention decisions or event inference.
Run offline tests: python3 skills/kohinoor/interval_coalesce.py --test
"""
import json
import sys


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get("intervals"), list):
        raise ValueError("intervals list required")
    ranges = []
    for pair in data["intervals"]:
        if (not isinstance(pair, list) or len(pair) != 2
                or any(type(n) is not int for n in pair) or pair[0] > pair[1]):
            raise ValueError("ordered integer endpoint pairs required")
        ranges.append(pair[:])
    result = []
    for start, end in sorted(ranges):
        if result and start <= result[-1][1]:
            result[-1][1] = max(result[-1][1], end)
        else:
            result.append([start, end])
    return result


def selftest():
    def rejects(value):
        try:
            run(value)
        except ValueError:
            return
        raise AssertionError("invalid input accepted")

    # Normal, messy, and incomplete input (all deterministic and offline).
    assert run({"intervals":[[1,4],[3,7]]}) == [[1,7]]
    assert run({"intervals":[[8,9],[1,2],[2,2],[3,3],[-2,0]]}) == [[-2,0],[1,2],[3,3],[8,9]]
    rejects({"intervals":[[1]]})
    rejects(None)
    rejects({"intervals": [[True, 2]]})
    assert run({"intervals": []}) == []
    print("PASS interval_coalesce")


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
  
