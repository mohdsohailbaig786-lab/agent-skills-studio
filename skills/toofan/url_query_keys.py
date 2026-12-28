"""Inventory decoded query-key occurrences in a supplied absolute HTTP(S) URL; never output values.
Usage: python3 skills/toofan/url_query_keys.py < input.txt
Tests: python3 skills/toofan/url_query_keys.py --test
Input: trusted-size UTF-8 stdin text. Output: JSON on stdout.
Failure: invalid input emits a generic JSON error and exits 1; no input echoed.
Network: none. Standard library only. Importing has no side effects.
"""
import json
import sys
from urllib.parse import urlsplit, parse_qsl
from collections import Counter

def inspect(text):
    u = urlsplit(text.strip())
    if u.scheme.lower() not in ('http', 'https') or not u.hostname:
        raise ValueError('absolute HTTP(S) URL required')
    counts = Counter(k for k, v in parse_qsl(u.query, keep_blank_values=True))
    return dict(sorted(counts.items()))


def selftest():
    # Normal input
    assert inspect('https://example.org/?a=1&a=2') == {'a': 2}
    # Messy input
    assert inspect('  https://example.org/?a+b=&x=1#z  ') == {'a b': 1, 'x': 1}
    # Incomplete / empty input
    try:
        inspect('/relative?a=1')
    except ValueError:
        pass
    else:
        raise AssertionError('relative URL accepted')
    print('PASS url_query_keys')


if __name__ == "__main__":
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError('unexpected arguments')
            result = inspect(sys.stdin.read())
            print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, RecursionError) as exc:
            print(json.dumps({'error': 'invalid or unsupported input'}))
            sys.exit(1)
          
