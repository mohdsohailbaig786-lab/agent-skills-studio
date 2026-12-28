"""Find repeated nonempty normalized header names in the first CSV record; ignore data rows.
Usage: python3 skills/toofan/csv_header_duplicates.py < input.txt
Tests: python3 skills/toofan/csv_header_duplicates.py --test
Input: trusted-size UTF-8 stdin text. Output: JSON on stdout.
Failure: invalid input emits a generic JSON error and exits 1; no input echoed.
Network: none. Standard library only. Importing has no side effects.
"""
import json
import sys
import csv
import io
from collections import Counter

def inspect(text):
    row = next(csv.reader(io.StringIO(text), strict=True), None)
    if row is None:
        raise ValueError('CSV header required')
    counts = Counter(s.strip().casefold() for s in row if s.strip())
    return {k: v for k, v in sorted(counts.items()) if v > 1}


def selftest():
    # Normal input
    assert inspect('a,b,a\n1,2,3') == {'a': 2}
    # Messy input
    assert inspect(' Name ,NAME,,"x,y","x,y"') == {'name': 2, 'x,y': 2}
    # Incomplete / empty input
    try:
        inspect('')
    except ValueError:
        pass
    else:
        raise AssertionError('empty input accepted')
    print('PASS csv_header_duplicates')


if __name__ == "__main__":
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError('unexpected arguments')
            result = inspect(sys.stdin.read())
            print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, RecursionError, csv.Error) as exc:
            print(json.dumps({'error': 'invalid or unsupported input'}))
            sys.exit(1)
          
