"""Locate all exact literal evidence spans in supplied source text.

Usage: echo '{"text":"banana","needle":"ana"}' | python3 skills/kohinoor/text_spans.py
Input: the JSON object shown; output: JSON list on stdout.
Failure: invalid/incomplete JSON or required fields -> stderr and exit 2.
Network: none; standard library only. No writes or import-time operations.
Case-sensitive literal matching, overlapping matches included. Offsets are zero-based Python Unicode code points with exclusive end, not bytes or graphemes. No semantic extraction or source verification.
Run offline tests: python3 skills/kohinoor/text_spans.py --test
"""
import json
import sys


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get("text"), str):
        raise ValueError("text string required")
    needle = data.get("needle")
    if not isinstance(needle, str) or not needle:
        raise ValueError("nonempty needle string required")
    text, start, spans = data["text"], 0, []
    while True:
        found = text.find(needle, start)
        if found < 0:
            return spans
        spans.append({"start": found, "end": found + len(needle)})
        start = found + 1


def selftest():
    def rejects(value):
        try:
            run(value)
        except ValueError:
            return
        raise AssertionError("invalid input accepted")

    # Normal, messy, and incomplete input (all deterministic and offline).
    assert run({"text":"banana","needle":"ana"}) == [{"start":1,"end":4},{"start":3,"end":6}]
    assert run({"text":"é\n x x ","needle":"x "}) == [{"start":3,"end":5},{"start":5,"end":7}]
    rejects({"text":"abc"})
    rejects(None)
    rejects({"text": "abc", "needle": ""})
    assert run({"text": "", "needle": "x"}) == []
    print("PASS text_spans")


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
  
