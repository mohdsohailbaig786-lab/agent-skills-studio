"""Count CRLF, lone LF and lone CR line terminators in saved text and detect mixed line endings.
Usage: python3 skills/toofan/text_newline_audit.py < input.txt
Tests: python3 skills/toofan/text_newline_audit.py --test
Input: trusted-size UTF-8 stdin text. Output: JSON on stdout.
Failure: invalid input emits a generic JSON error and exits 1; no input echoed.
Network: none. Standard library only. Importing has no side effects.
"""
import json
import sys


def inspect(text):
    crlf = text.count('\r\n')
    lf = text.count('\n') - crlf
    cr = text.count('\r') - crlf
    return {'crlf': crlf, 'lf': lf, 'cr': cr,
            'mixed': sum(n > 0 for n in (crlf, lf, cr)) > 1,
            'terminated': text.endswith(('\r', '\n'))}


def selftest():
    # Normal input
    assert inspect('a\nb\n') == {'crlf': 0, 'lf': 2, 'cr': 0, 'mixed': False, 'terminated': True}
    # Messy input
    assert inspect('a\r\nb\nc\rd')['mixed'] is True
    # Incomplete / empty input
    assert inspect('') == {'crlf': 0, 'lf': 0, 'cr': 0, 'mixed': False, 'terminated': False}
    print('PASS text_newline_audit')


if __name__ == "__main__":
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError('unexpected arguments')
            result = inspect(sys.stdin.buffer.read().decode('utf-8'))
            print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, RecursionError) as exc:
            print(json.dumps({'error': 'invalid or unsupported input'}))
            sys.exit(1)
            
