"""Inventory MIME tree media types from saved email text without headers, addresses, filenames or payloads.
Usage: python3 skills/toofan/email_mime_inventory.py < input.txt
Tests: python3 skills/toofan/email_mime_inventory.py --test
Input: trusted-size UTF-8 stdin text. Output: JSON on stdout.
Failure: invalid input emits a generic JSON error and exits 1; no input echoed.
Network: none. Standard library only. Importing has no side effects.
"""
import json
import sys
from email import policy
from email.parser import Parser

def inspect(text):
    if not text.strip():
        raise ValueError('email text required')
    msg = Parser(policy=policy.default).parsestr(text)
    return [{'type': part.get_content_type(), 'multipart': part.is_multipart(),
             'defects': len(part.defects)} for part in msg.walk()]


def selftest():
    # Normal input
    assert inspect('Subject: demo\n\nhello') == [{'type': 'text/plain', 'multipart': False, 'defects': 0}]
    # Messy input
    parts = inspect('MIME-Version: 1.0\nContent-Type: multipart/mixed; boundary=x\n\n--x\nContent-Type: text/html\n\n<b>x</b>\n--x--\n')
    assert [p['type'] for p in parts] == ['multipart/mixed', 'text/html']
    # Incomplete / empty input
    try:
        inspect('   ')
    except ValueError:
        pass
    else:
        raise AssertionError('empty email accepted')
    print('PASS email_mime_inventory')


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
          
