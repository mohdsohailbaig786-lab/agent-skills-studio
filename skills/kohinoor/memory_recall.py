"""Recall records by exact case-insensitive key and retain provenance.

Usage: python3 memory_recall.py < input.json
       python3 memory_recall.py --test
Input: JSON object; topic string and records array with key, value, source, date.
Output: JSON on stdout; matches, conflict flag and message.
Failure: malformed JSON or incompatible field types exit nonzero.
Offline: Python standard library only; no network or file writes.
"""
import argparse
import json
import sys


def run(d):
    if not isinstance(d, dict):
        raise ValueError('expected a JSON object')
    topic = d.get('topic','').strip().casefold()
    hits = [r for r in d.get('records',[]) if topic and r.get('key','').strip().casefold() == topic and all(r.get(k) for k in ('value','source','date'))]
    return dict(matches=hits, conflict=len({r['value'] for r in hits})>1, message='matching records' if hits else 'no matching records')


def selftest():
    r = dict(key='tea', value='green', source='note', date='2026-12-28')
    assert run(dict(topic='tea',records=[r]))['matches'] == [r]
    assert run(dict(topic=' TEA ',records=[r,dict(r,value='black')]))['conflict']
    assert run(dict(topic='coffee',records=[r]))['message'] == 'no matching records'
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
