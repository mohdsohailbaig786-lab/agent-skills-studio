"""Resolve an RFC 6901 plain JSON Pointer in a supplied JSON envelope.
Usage: python3 skills/toofan/json_pointer.py < input.txt
Input: UTF-8 stdin. Output: JSON on stdout.
Failures: invalid input emits a generic JSON error and exits 2.
Network: none; standard library only. Self-check: --test.
Limit: input is processed in memory; saved text only, not live fetching.
"""
import sys
import json

import json
import re

def inspect(text):
    envelope = json.loads(text)
    pointer = envelope.get('pointer')
    if not isinstance(pointer, str) or (pointer and not pointer.startswith('/')):
        raise ValueError('pointer must be empty or start with /')
    if 'document' not in envelope:
        raise ValueError('document required')
    node = envelope['document']
    for raw in pointer.split('/')[1:] if pointer else []:
        if re.search(r'~(?![01])', raw):
            raise ValueError('invalid pointer escape')
        token = raw.replace('~1', '/').replace('~0', '~')
        if isinstance(node, dict):
            node = node[token]
        elif isinstance(node, list) and re.fullmatch(r'0|[1-9][0-9]*', token):
            node = node[int(token)]
        else:
            raise ValueError('unresolvable pointer')
    return {'value': node}

def selftest():
    # normal case
    assert inspect("{\"document\":{\"a\":[3]},\"pointer\":\"/a/0\"}") == {'value': 3}
    # messy case
    assert inspect("{\"document\":{\"a/b\":{\"~\":false}},\"pointer\":\"/a~1b/~0\"}") == {'value': False}
    # incomplete/failure case
    try:
        inspect("{\"document\":[]}")
    except (ValueError, TypeError, KeyError, IndexError, AttributeError):
        pass
    else:
        raise AssertionError("expected invalid input")
    print("PASS json_pointer (normal, messy, incomplete)")

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            print(json.dumps(inspect(sys.stdin.read()), ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError):
            print(json.dumps({"error": "invalid or incomplete input"}))
            sys.exit(2)
