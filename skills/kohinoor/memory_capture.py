"""Propose memory from structured candidate notes without mutating existing records.

Usage: python3 memory_capture.py < input.json
       python3 memory_capture.py --test
Input: JSON object; existing and notes arrays of objects with key, value, source, date strings.
Output: JSON on stdout; proposed, conflicts and incomplete.
Failure: malformed JSON or incompatible field types exit nonzero.
Offline: Python standard library only; no network or file writes.
"""
import argparse
import json
import sys


def run(d):
    if not isinstance(d, dict):
        raise ValueError('expected a JSON object')
    seen = {}
    proposed, conflicts, incomplete = [], [], []
    for row in d.get('existing', []):
        seen.setdefault(row['key'].strip().casefold(), set()).add(row['value'])
    for row in d.get('notes', []):
        if not all(isinstance(row.get(k), str) and row[k].strip() for k in ('key','value','source','date')):
            incomplete.append(row)
            continue
        values = seen.setdefault(row['key'].strip().casefold(), set())
        if values and values != {row['value']}:
            conflicts.append({'candidate': row, 'existing_values': sorted(values)})
        elif not values:
            proposed.append(row)
            values.add(row['value'])
    blocked = {x['candidate']['key'].strip().casefold() for x in conflicts}
    return dict(proposed=[r for r in proposed if r['key'].strip().casefold() not in blocked], conflicts=conflicts, incomplete=incomplete)


def selftest():
    r = dict(key='tea', value='green', source='note', date='2026-12-28')
    assert run({'notes':[r]})['proposed'] == [r]
    assert not run({'notes':[r, dict(r, key=' TEA ', value='black')]})['proposed']
    assert run({'notes':[{}]})['incomplete'] == [{}]
    print('PASS (3 cases)')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        return 0
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=True))
    except (ValueError, TypeError, AttributeError, KeyError) as exc:
        print(f'Invalid input: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
