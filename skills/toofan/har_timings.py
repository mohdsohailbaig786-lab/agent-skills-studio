"""Summarize saved HAR entry timings without URLs or headers.
Usage: python3 skills/toofan/har_timings.py < input.txt
Input: UTF-8 stdin. Output: JSON on stdout.
Failures: invalid input emits a generic JSON error and exits 2.
Network: none; standard library only. Self-check: --test.
Limit: input is processed in memory; saved text only, not live fetching.
"""
import sys
import json

import json

def inspect(text):
    data = json.loads(text)
    entries = data.get('log', {}).get('entries')
    if not isinstance(entries, list):
        raise ValueError('log.entries must be a list')
    valid, skipped = [], 0
    for entry in entries:
        value = entry.get('time') if isinstance(entry, dict) else None
        if isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value < float('inf'):
            valid.append(value)
        else:
            skipped += 1
    return {'count': len(valid), 'skipped': skipped, 'total_ms': sum(valid), 'max_ms': max(valid, default=None)}

def selftest():
    # normal case
    assert inspect("{\"log\":{\"entries\":[{\"time\":12},{\"time\":8}]}}") == {'count': 2, 'skipped': 0, 'total_ms': 20, 'max_ms': 12}
    # messy case
    assert inspect("{\"log\":{\"entries\":[null,{\"time\":-1},{\"time\":true},{\"time\":2}]}}") == {'count': 1, 'skipped': 3, 'total_ms': 2, 'max_ms': 2}
    # incomplete/failure case
    try:
        inspect("{}")
    except (ValueError, TypeError, KeyError, IndexError, AttributeError):
        pass
    else:
        raise AssertionError("expected invalid input")
    print("PASS har_timings (normal, messy, incomplete)")

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            print(json.dumps(inspect(sys.stdin.read()), ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError):
            print(json.dumps({"error": "invalid or incomplete input"}))
            sys.exit(2)
