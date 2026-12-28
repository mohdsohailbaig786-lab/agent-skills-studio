"""Inventory security attributes on saved Set-Cookie lines without exposing cookie values.
Usage: python3 skills/toofan/cookie_flags.py < input.txt
Input: UTF-8 stdin. Output: JSON on stdout.
Failures: invalid input emits a generic JSON error and exits 2.
Network: none; standard library only. Self-check: --test.
Limit: input is processed in memory; saved text only, not live fetching.
"""
import sys
import json

def inspect(text):
    result = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        if line.lower().startswith('set-cookie:'):
            line = line.split(':', 1)[1]
        parts = [part.strip() for part in line.split(';')]
        name, sep, _ = parts[0].partition('=')
        if not sep or not name.strip():
            raise ValueError(f'invalid cookie at line {number}')
        attrs = {}
        for part in parts[1:]:
            key, _, value = part.partition('=')
            attrs[key.lower()] = value.strip()
        same = attrs.get('samesite', '').lower()
        result.append({'line': number, 'secure': 'secure' in attrs, 'httponly': 'httponly' in attrs, 'samesite': same if same in ('strict', 'lax', 'none') else 'unspecified', 'none_without_secure': same == 'none' and 'secure' not in attrs})
    return result

def selftest():
    # normal case
    assert inspect("Set-Cookie: a=x; Secure; HttpOnly; SameSite=Lax") == [{'line': 1, 'secure': True, 'httponly': True, 'samesite': 'lax', 'none_without_secure': False}]
    # messy case
    assert inspect(" a=x ; sAMESite=None ") == [{'line': 1, 'secure': False, 'httponly': False, 'samesite': 'none', 'none_without_secure': True}]
    # incomplete/failure case
    try:
        inspect("missing")
    except (ValueError, TypeError, KeyError, IndexError, AttributeError):
        pass
    else:
        raise AssertionError("expected invalid input")
    print("PASS cookie_flags (normal, messy, incomplete)")

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            print(json.dumps(inspect(sys.stdin.read()), ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError):
            print(json.dumps({"error": "invalid or incomplete input"}))
            sys.exit(2)
