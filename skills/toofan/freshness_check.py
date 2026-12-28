"""Report ages in calendar days for event, publication and check dates relative to explicit as_of dates.
Usage: python3 freshness_check.py < rows.json; python3 freshness_check.py --test
Input: JSON array of objects (URL strings for source_dedupe); see test examples.
Output: JSON on stdout. Invalid JSON or wrong input shape exits nonzero.
Network: none. Standard library only.
"""
import argparse
import json
import sys

from datetime import date

def parse(value):
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        return None

def run(rows):
    out = []
    for r in rows:
        base = parse(r.get('as_of'))
        ages = {}
        for key in ('event','published','checked'):
            day = parse(r.get(key))
            ages[key] = (base-day).days if base and day else None
        out.append(ages)
    return out


def selftest():
    result = run([{'as_of':'2026-12-28','event':'2026-12-01','published':'2026-12-27','checked':'2026-12-28'}])
    if not (result==[{'event':27,'published':1,'checked':0}]):
        raise AssertionError('normal case failed')
    result = run([{'as_of':'2026-12-28','event':'2026-02-30','published':'2026-12-29'}])
    if not (result[0]['event'] is None and result[0]['published']==-1):
        raise AssertionError('messy case failed')
    result = run([{}])
    if not (all(v is None for v in result[0].values())):
        raise AssertionError('incomplete case failed')
    print('PASS: freshness_check (normal, messy, incomplete)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        return
    try:
        rows = json.load(sys.stdin)
        expected = dict
        if not isinstance(rows,list) or not all(isinstance(r,expected) for r in rows):
            raise ValueError('unexpected input shape')
        print(json.dumps(run(rows), allow_nan=False))
    except (TypeError, ValueError) as exc:
        parser.exit(2, f'Invalid input: {exc}\n')


if __name__ == '__main__':
    main()
