"""LANGUAGE companion v1: audit named-placeholder parity before localization.

python3 skills/shaheen/language_placeholder_audit.py '{name}: {n}' '{n}: {naam}'
python3 skills/shaheen/language_placeholder_audit.py --test

Opt-in preflight, not translation or template rendering. Only bare Python
identifier fields are accepted; {{ and }} escape literal braces. Conversions,
format specs, positional fields and attribute/index access are rejected.
Repeated fields must retain their multiplicity; word order may change.
Offline stdlib only. No files, legacy routes or text are modified.
"""
import argparse
from collections import Counter
import json
from string import Formatter


def placeholder_counts(text):
    """Return case-sensitive field counts; reject malformed/unsupported syntax."""
    if not isinstance(text, str):
        raise TypeError('template must be a string')
    result = Counter()
    for literal, field, spec, conversion in Formatter().parse(text):
        if field is None:
            continue
        if not field.isidentifier() or spec or conversion is not None:
            raise ValueError('only bare named placeholders are supported')
        result[field] += 1
    return dict(sorted(result.items()))


def audit(source, candidate):
    """Report missing/extra counts, not an assessment of translation quality.

    Invalid templates raise ValueError rather than returning a false clean bill.
    Output contains names/counts only, not the surrounding potentially private text.
    """
    left = Counter(placeholder_counts(source))
    right = Counter(placeholder_counts(candidate))
    missing = dict(sorted((left - right).items()))
    extra = dict(sorted((right - left).items()))
    return {'ok': not (missing or extra), 'missing': missing, 'extra': extra}


def selftest():
    assert audit('Hi {name}, {n}', '{n} سلام {name}') == {
        'ok': True, 'missing': {}, 'extra': {}}
    assert audit('{x} {x}', '{x} {y}') == {
        'ok': False, 'missing': {'x': 1}, 'extra': {'y': 1}}
    assert audit('{Name}', '{name}')['missing'] == {'Name': 1}
    assert audit('', '')['ok']
    assert placeholder_counts('{{name}} {{{name}}}') == {'name': 1}
    assert placeholder_counts('سلام {نام} {नाम}') == {'نام': 1, 'नाम': 1}
    for bad in ('{', '}', '{}', '{0}', '{a.b}', '{a[0]}',
                '{x!r}', '{x:03}', '{x:{width}}'):
        try:
            placeholder_counts(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('accepted invalid template: ' + bad)
    for bad in (None, 42, [], {}):
        try:
            placeholder_counts(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('accepted non-text')
    print('LANGUAGE placeholder audit selftest PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('source', nargs='?')
    parser.add_argument('candidate', nargs='?')
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    if args.source is None or args.candidate is None:
        parser.error('source and candidate are required')
    try:
        result = audit(args.source, args.candidate)
    except (TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
