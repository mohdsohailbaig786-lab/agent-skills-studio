"""Arrange supplied handoff entries by explicit status without rewriting claims.

Usage: python3 handoff_digest.py < input.json
       python3 handoff_digest.py --test
Input: JSON object; entries array with text, status and optional evidence; completed needs evidence.
Output: JSON on stdout; completed, open, blockers, next and unverified buckets.
Failure: malformed JSON or incompatible field types exit nonzero.
Offline: Python standard library only; no network or file writes.
"""
import argparse
import json
import sys


def run(d):
    if not isinstance(d, dict):
        raise ValueError('expected a JSON object')
    result = {k: [] for k in ('completed','open','blockers','next','unverified')}
    for row in d.get('entries', []):
        status = row.get('status')
        text = row.get('text','')
        if not text.strip() or status not in result or (status == 'completed' and (not row.get('evidence','').strip() or 'planned' in text.casefold().split())):
            status = 'unverified'
        result[status].append(row)
    return result


def selftest():
    r = dict(text='tests passed',status='completed',evidence='CI run 1')
    assert run(dict(entries=[r]))['completed'] == [r]
    assert run(dict(entries=[dict(r,text='tests planned')]))['completed'] == []
    assert run(dict(entries=[{}]))['unverified'] == [{}]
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
