"""Apply an explicit simultaneous top-level field rename map to one record. Refuse output key collisions; no aliases or nested migration.

Usage: echo '{"record":{"memo":"hi"},"mapping":{"memo":"note"}}' | python3 skills/kohinoor/field_rename.py
Test: python3 skills/kohinoor/field_rename.py --test
Input: one JSON object on stdin as illustrated above. Output: JSON on stdout.
Failure: invalid/incomplete input prints an error to stderr and exits 2.
Offline, standard library only; no network, keys, file writes or import side effects.
Supplied values are not independently verified; input is never mutated.
"""
import json
import sys


def run(data):
    if not isinstance(data, dict):
        raise ValueError('input must be an object')
    record, mapping = data.get('record'), data.get('mapping')
    if not isinstance(record, dict) or not isinstance(mapping, dict):
        raise ValueError('record and mapping objects required')
    if any(not isinstance(v, str) or not v.strip() for v in mapping.values()):
        raise ValueError('target names must be nonblank strings')
    unknown = set(mapping) - set(record)
    if unknown:
        raise ValueError('mapping contains absent source fields')
    result = {}
    for key, value in record.items():
        target = mapping.get(key, key)
        if target in result:
            raise ValueError('output field collision')
        result[target] = value
    return result


def selftest():
    # Normal input
    assert run({'record': {'a': 1}, 'mapping': {'a': 'b'}}) == {'b': 1}
    # Messy input: preserve literal values, do not silently infer meaning.
    assert run({'record': {'a': None, 'b': ''}, 'mapping': {'a': 'b', 'b': 'a'}}) == {'b': None, 'a': ''}
    # Incomplete or invalid input
    for invalid in [{}, {'record': {'a': 1, 'b': 2}, 'mapping': {'a': 'b'}}, None]:
        try:
            run(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('field_rename: PASS (normal, messy, incomplete)')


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
