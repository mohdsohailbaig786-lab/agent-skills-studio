"""Pivot previously adjudicated option verdicts into a requirement-by-option matrix.
Usage: python3 constraint_matrix.py < rows.json; python3 constraint_matrix.py --test
Input: JSON array of objects (URL strings for source_dedupe); see test examples.
Output: JSON on stdout. Invalid JSON or wrong input shape exits nonzero.
Network: none. Standard library only.
"""
import argparse
import json
import sys

def run(rows):
    columns = list(dict.fromkeys(r['option'] for r in rows if r.get('option')))
    requirements = list(dict.fromkeys(r['requirement'] for r in rows if r.get('requirement')))
    cells = {}
    for r in rows:
        key = (r.get('requirement'), r.get('option'))
        if not all(key):
            continue
        verdict = str(r.get('verdict') or '').strip().lower()
        cells.setdefault(key, set()).add(verdict if verdict in ('met','not met') and r.get('evidence') else 'unverified')
    def cell(requirement, option):
        values = cells.get((requirement, option), set())
        return next(iter(values)) if len(values)==1 else 'unverified'
    return {'options':columns, 'rows':[{'requirement':req,'cells':[cell(req,opt) for opt in columns]} for req in requirements]}


def selftest():
    row = dict(option='A',requirement='capacity',verdict='met',evidence='Seats four')
    if run([row])['rows'][0]['cells'] != ['met']:
        raise AssertionError('normal')
    if run([row,dict(row,verdict=' NOT MET ')])['rows'][0]['cells'] != ['unverified']:
        raise AssertionError('messy')
    if run([row,dict(option='B')])['rows'][0]['cells'] != ['met','unverified']:
        raise AssertionError('incomplete')
    print('PASS: constraint_matrix (normal, messy, incomplete)')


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
