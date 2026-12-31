"""LANGUAGE companion: compare decimal-literal multisets across localizations.

API audit_numbers(source, localized) returns parity and missing/extra counts.
Unicode Nd digits, ASCII/Arabic decimal dot and ASCII/Unicode minus normalize
without floats. Order and trailing decimal zeroes are ignored. Repetitions
matter. Comma/group separators between digits and scientific notation fail
closed (ValueError); this is deliberately NOT a locale-aware number parser.
Dates/IDs/fractions are component literals; units, percentages, number words,
meaning and numeric roles are NOT checked. A pass is not translation approval.
CLI: JSON {"source": "2 files", "localized": "۲ files"} on stdin.
Exit 0 parity, 1 mismatch, 2 invalid request. --test runs offline stdlib tests.
Only canonical literals/counts leave the API, not surrounding prose. No writes.
"""
import argparse
from collections import Counter
import json
import re
import sys
import unicodedata

_LITERAL = re.compile(r'[+\-\u2212]?\d+(?:[.\u066b]\d+)?')
_UNSUPPORTED = re.compile(r'\d[,\u066c]\d|\d[eE][+\-\u2212]?\d')


def _counts(text):
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    if _UNSUPPORTED.search(text):
        raise ValueError('grouping, decimal commas and exponents are unsupported')
    result = Counter()
    for found in _LITERAL.finditer(text):
        raw = found.group().replace('\u2212', '-').replace('\u066b', '.')
        raw = ''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c
                      for c in raw)
        negative = raw.startswith('-')
        whole, _, fraction = raw.lstrip('+-').partition('.')
        whole = whole.lstrip('0') or '0'
        fraction = fraction.rstrip('0')
        value = whole + ('.' + fraction if fraction else '')
        if negative and value != '0':
            value = '-' + value
        result[value] += 1
    return result


def audit_numbers(source, localized):
    """Compare exact decimal values with multiplicity, without float rounding."""
    left, right = _counts(source), _counts(localized)
    missing, extra = left - right, right - left
    return {'ok': left == right, 'missing': dict(sorted(missing.items())),
            'extra': dict(sorted(extra.items()))}


def selftest():
    """Synthetic multilingual fixtures; no files, network or optional packages."""
    assert audit_numbers('Pay 12.50; 2 files', '۲ files; ۱۲٫۵۰ pay')['ok']
    assert audit_numbers('-0.00 +001.200', '۰ 1.2')['ok']
    assert audit_numbers('minus -12.5', '\u2212۱۲٫۵')['ok']
    assert audit_numbers('३ books ३', '3 3')['ok']
    assert audit_numbers('', 'salam') == {'ok': True, 'missing': {}, 'extra': {}}
    assert audit_numbers('2 2', '2 3') == {
        'ok': False, 'missing': {'2': 1}, 'extra': {'3': 1}}
    assert audit_numbers('-2', '2')['missing'] == {'-2': 1}
    assert not audit_numbers('0.1', '0.10000000000000000000001')['ok']
    assert audit_numbers('9' * 200, '9' * 200)['ok']
    assert not audit_numbers('9' * 200, '9' * 199)['ok']
    assert audit_numbers('v12/id3', '3/12')['ok']  # documented component policy
    assert audit_numbers('2.0', '2')['ok']
    for value in ('1,000', '1,5', '۱\u066c۰۰۰', '2e3', '2E-3'):
        for pair in ((value, ''), ('', value)):
            try:
                audit_numbers(*pair)
            except ValueError:
                pass
            else:
                raise AssertionError('unsupported numeric syntax accepted')
    for bad in (None, 2, [], {}, True):
        for pair in ((bad, ''), ('', bad)):
            try:
                audit_numbers(*pair)
            except TypeError:
                pass
            else:
                raise AssertionError('invalid type accepted')
    print('LANGUAGE numeric parity selftests PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    try:
        request = json.load(sys.stdin)
        if not isinstance(request, dict) or set(request) != {'source', 'localized'}:
            raise ValueError('expected source and localized fields only')
        result = audit_numbers(request['source'], request['localized'])
    except (ValueError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
  
