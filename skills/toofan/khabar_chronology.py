"""KHABAR companion: audit dateline order without rearranging headlines.
Usage: python3 skills/toofan/khabar_chronology.py < edition.json ; --test
Input: {observed_at: aware ISO datetime, headlines: KHABAR headline list}.
Published accepts aware ISO or RFC email dates. Unknown/naive dates stay unknown.
Output: one-based missing/invalid/future positions, adjacent dated order breaks
for newest-first feeds, and valid publication span in seconds. Unknown dates break
adjacency. Equal dates are allowed. Future means strictly after observed_at.
No network/cache writes, age ranking or truth/freshness guarantee. Stdlib only.
"""
import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import sys


def stamp(value, email=False):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('aware datetime required')
    try:
        result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        if not email:
            raise
        result = parsedate_to_datetime(value)
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError('timezone required')
    return result.astimezone(timezone.utc)


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get('headlines'), list):
        raise ValueError('headlines list required')
    if len(data['headlines']) > 10000:
        raise ValueError('at most 10000 headlines')
    observed = stamp(data.get('observed_at'))
    missing, invalid, future, breaks, valid = [], [], [], [], []
    previous = None
    for position, row in enumerate(data['headlines'], 1):
        if not isinstance(row, dict):
            raise ValueError('headline object required')
        value = row.get('published')
        if value is None or value == '':
            missing.append(position)
            previous = None
            continue
        try:
            current = stamp(value, email=True)
        except (ValueError, TypeError, IndexError, OverflowError):
            invalid.append(position)
            previous = None
            continue
        valid.append(current)
        if current > observed:
            future.append(position)
        if previous is not None and current > previous:
            breaks.append([position - 1, position])
        previous = current
    return {'valid_dates': len(valid), 'missing_positions': missing,
            'invalid_positions': invalid, 'future_positions': future,
            'newest_first_breaks': breaks,
            'publication_span_seconds': (max(valid) - min(valid)).total_seconds() if valid else None}


def selftest():
    def sample(*values):
        return {'observed_at': '2026-12-31T12:00:00Z',
                'headlines': [{'published': value} for value in values]}
    r = run(sample('Thu, 31 Dec 2026 12:00:00 +0000', '2026-12-31T13:00:00+02:00', '2026-12-31T13:00:00Z'))
    assert r['future_positions'] == [3] and r['newest_first_breaks'] == [[2, 3]]
    assert r['publication_span_seconds'] == 7200 and r['valid_dates'] == 3
    r = run(sample(None, '', 'bad', '2026-12-31', '2026-12-31T12:00:00Z'))
    assert r['missing_positions'] == [1, 2] and r['invalid_positions'] == [3, 4]
    assert not r['newest_first_breaks'] and not r['future_positions']
    assert run(sample())['publication_span_seconds'] is None
    assert not run(sample('2026-12-31T12:00:00Z', '2026-12-31T12:00:00Z'))['newest_first_breaks']
    for bad in ({}, {'headlines': [], 'observed_at': '2026-12-31'},
                {'headlines': [None], 'observed_at': '2026-12-31T12:00:00Z'}):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid envelope accepted')
    print('PASS: khabar_chronology (RFC/ISO, offsets, future, adjacency, unknown, validation)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
    except (ValueError, TypeError, KeyError, OverflowError) as exc:
        parser.exit(2, 'Invalid input: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
