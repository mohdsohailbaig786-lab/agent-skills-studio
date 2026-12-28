"""Profile top-level field presence and JSON types in saved JSONL objects; no inference or data mutation.
Usage: python3 skills/toofan/jsonl_shape.py < input.txt
Example input: {"name":"sample"}
Input: UTF-8 text on stdin. Output: JSON on stdout.
Failure: malformed/empty input raises ValueError; CLI exits 2 with stderr.
Network: none; standard library only. No files are written.
Self-test: python3 skills/toofan/jsonl_shape.py --test (normal, messy, incomplete).
"""
import json
import sys


def type_name(value):
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'boolean'
    if isinstance(value, (int, float)):
        return 'number'
    if isinstance(value, str):
        return 'string'
    return 'array' if isinstance(value, list) else 'object'


def reject_constant(value):
    raise ValueError('non-JSON constant: ' + value)


def parse(text):
    fields, count = {}, 0
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, parse_constant=reject_constant)
        except ValueError as exc:
            raise ValueError('invalid JSON on line %d' % number) from exc
        if not isinstance(row, dict):
            raise ValueError('line %d is not an object' % number)
        count += 1
        for key, value in row.items():
            field = fields.setdefault(key, {'present': 0, 'types': set()})
            field['present'] += 1
            field['types'].add(type_name(value))
    if not count:
        raise ValueError('no records')
    return {'records': count, 'fields': {key: {'present': value['present'], 'missing': count - value['present'], 'types': sorted(value['types'])} for key, value in sorted(fields.items())}}


def selftest():
    assert parse('{"a":1}\n{"a":2}')['fields']['a'] == {'present': 2, 'missing': 0, 'types': ['number']}
    assert parse(' \n {"a":true} \n{}\n{"a":null}\n')['fields']['a'] == {'present': 2, 'missing': 1, 'types': ['boolean', 'null']}
    for bad in ['', '{"a":', '[]', '{"a":NaN}']:
        try:
            parse(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete JSONL accepted')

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
          
