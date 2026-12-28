"""Read an exact RFC 6901 JSON Pointer from a supplied document.
Usage: echo '{"document":{"notes":["memo"]},"pointer":"/notes/0"}' | python3 skills/kohinoor/json_pointer_read.py
Test: python3 skills/kohinoor/json_pointer_read.py --test
Input: JSON object with document and string pointer. Output: selected JSON value.
Failure: malformed escapes, noncanonical indices, absent targets or incomplete
input print stderr and exit 2. No mutation, fuzzy recall or filesystem access.
Offline standard library; no network, credentials or import-time operations.
Empty pointer returns whole document. Hyphen append token is not a read index.
"""
import json
import sys


def run(data):
    if not isinstance(data, dict) or 'document' not in data or not isinstance(data.get('pointer'), str):
        raise ValueError('document and string pointer required')
    pointer, value = data['pointer'], data['document']
    if pointer == '':
        return value
    if not pointer.startswith('/'):
        raise ValueError('pointer must start with slash')
    for raw in pointer[1:].split('/'):
        i = 0
        while i < len(raw):
            if raw[i] == '~':
                if i + 1 >= len(raw) or raw[i + 1] not in '01':
                    raise ValueError('invalid pointer escape')
                i += 1
            i += 1
        key = raw.replace('~1', '/').replace('~0', '~')
        if isinstance(value, dict) and key in value:
            value = value[key]
        elif isinstance(value, list) and key.isascii() and key.isdigit() and (key == '0' or not key.startswith('0')):
            index = int(key)
            if index >= len(value):
                raise ValueError('array index out of range')
            value = value[index]
        else:
            raise ValueError('pointer target absent or incompatible')
    return value


def selftest():
    # Normal
    assert run({'document': {'notes': ['memo']}, 'pointer': '/notes/0'}) == 'memo'
    # Messy escaped keys and null
    assert run({'document': {'a/b': {'~': None}}, 'pointer': '/a~1b/~0'}) is None
    assert run({'document': {'~1': 2}, 'pointer': '/~01'}) == 2
    assert run({'document': [], 'pointer': ''}) == []
    # Incomplete and invalid
    for bad in [{}, None, {'document': {}, 'pointer': '/absent'},
                {'document': [1], 'pointer': '/01'},
                {'document': {}, 'pointer': '/~2'},
                {'document': [], 'pointer': '/0'}]:
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('json_pointer_read PASS: normal, messy, incomplete')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError('use stdin JSON or --test')
            print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
        except (ValueError, TypeError, OverflowError, RecursionError) as exc:
            print('error: ' + str(exc), file=sys.stderr)
            sys.exit(2)
