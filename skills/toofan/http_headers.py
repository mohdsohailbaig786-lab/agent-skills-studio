"""Parse a saved HTTP header block, retaining repeated fields; no request is made.
Usage: python3 skills/toofan/http_headers.py < input.txt
Example input: Content-Type: text/plain
Input: UTF-8 text on stdin. Output: JSON on stdout.
Failure: malformed/empty input raises ValueError; CLI exits 2 with stderr.
Network: none; standard library only. No files are written.
Self-test: python3 skills/toofan/http_headers.py --test (normal, messy, incomplete).
"""
import json
import sys

import re


def parse(text):
    result = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.startswith('HTTP/'):
            if not re.fullmatch(r'HTTP/\S+\s+\d{3}(?:\s+.*)?', line):
                raise ValueError('invalid status line')
            continue
        if ':' not in line or line[:1].isspace():
            raise ValueError('invalid header or obsolete folding')
        key, value = line.split(':', 1)
        if not re.fullmatch(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+", key):
            raise ValueError('invalid header name')
        result.setdefault(key.lower(), []).append(value.strip())
    if not result:
        raise ValueError('no headers')
    return result


def selftest():
    assert parse('Content-Type: text/plain') == {'content-type': ['text/plain']}
    assert parse('HTTP/1.1 200 OK\r\nX-A: one\r\nx-a: two\r\n') == {'x-a': ['one', 'two']}
    for bad in ['', 'X-Incomplete', ' X: folded']:
        try:
            parse(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete header accepted')

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
        print("PASS: normal, messy, incomplete")
    else:
        try:
            if len(sys.argv) != 1:
                raise ValueError("use stdin or --test")
            print(json.dumps(parse(sys.stdin.read()), ensure_ascii=False))
        except (ValueError, TypeError) as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(2)
