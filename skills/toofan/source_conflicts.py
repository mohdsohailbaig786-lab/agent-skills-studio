"""Group disagreements between cited values for the same field. Values should already share units.
Usage: python3 source_conflicts.py < rows.json; python3 source_conflicts.py --test
Input: JSON array of objects (URL strings for source_dedupe); see test examples.
Output: JSON on stdout. Invalid JSON or wrong input shape exits nonzero.
Network: none. Standard library only.
"""
import argparse
import json
import sys

import json

def run(rows):
    groups = {}
    for r in rows:
        field, source, value = r.get('field'), r.get('source'), r.get('value')
        if not field or not source or value is None:
            continue
        bucket = groups.setdefault(field, {})
        bucket.setdefault(json.dumps(value, sort_keys=True), []).append(r)
    return {k:list(v.values()) for k,v in groups.items() if len(v)>1}


def selftest():
    result = run([{'field':'price','source':'A','value':20},{'field':'price','source':'B','value':25}])
    if not (len(result['price'])==2):
        raise AssertionError('normal case failed')
    result = run([{'field':'price','source':'A','value':20},{'field':'price','source':'B','value':20}])
    if not (result=={}):
        raise AssertionError('messy case failed')
    result = run([{'field':'price','value':20}])
    if not (result=={}):
        raise AssertionError('incomplete case failed')
    print('PASS: source_conflicts (normal, messy, incomplete)')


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
