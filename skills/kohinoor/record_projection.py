"""Project explicit fields into minimal record views; distinguish absent from null.
Usage: echo '{"records":[{"name":"memo"}],"fields":["name"]}' | python3 skills/kohinoor/record_projection.py
Test: python3 skills/kohinoor/record_projection.py --test
Input: JSON records list of objects and unique string fields list.
Output: JSON selected records and missing-field lists. No schema/truth validation.
Failure: invalid/incomplete input -> stderr and exit 2. Inputs are not mutated.
Offline standard library; no network, keys, files or import-time operations.
Omitted fields are not a security boundary; not coverage statistics.
"""
import json
import sys


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    records, fields = data.get('records'), data.get('fields')
    if not isinstance(records, list) or any(not isinstance(r, dict) for r in records):
        raise ValueError('records must be objects')
    if not isinstance(fields, list) or any(not isinstance(k, str) or not k for k in fields):
        raise ValueError('fields must be nonempty strings')
    if len(set(fields)) != len(fields):
        raise ValueError('duplicate fields')
    return [{'record': {k: r[k] for k in fields if k in r},
             'missing': [k for k in fields if k not in r]} for r in records]


def selftest():
    # Normal
    assert run({'records': [{'a': 1, 'b': 2}], 'fields': ['a']}) == [{'record': {'a': 1}, 'missing': []}]
    # Messy
    assert run({'records': [{'a': None}, {}], 'fields': ['a']}) == [{'record': {'a': None}, 'missing': []}, {'record': {}, 'missing': ['a']}]
    # Incomplete and invalid
    for bad in [{}, None, {'records': [{}]}, {'records': [], 'fields': ['a', 'a']}]:
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('record_projection PASS: normal, messy, incomplete')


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
