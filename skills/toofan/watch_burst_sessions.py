"""WATCH companion: summarize per-root event bursts in saved history.
Usage: python3 skills/toofan/watch_burst_sessions.py < history.json ; --test
Input: {history: Watcher.history() list, gap_seconds: finite nonnegative number}.
Events sort stably in UTC within each root. A session continues when consecutive
EVENT timestamps differ by <= gap (default 5s); chaining can exceed gap overall.
Output: UTC start/end, duration, event-type counts and distinct path count.
No event deduplication: repeated polls count as supplied. Empty records create no
sessions. Missing legacy timestamps are skipped and counted after validation.
Not delete/add pairing, interval merging, live debouncing, hooks or move inference.
Offline stdlib, no filesystem/network/state changes. Invalid input exits 2.
"""
import argparse
from datetime import datetime, timezone
import json
import math
import sys


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get('history'), list):
        raise ValueError('history envelope required')
    gap = data.get('gap_seconds', 5)
    if isinstance(gap, bool) or not isinstance(gap, (int, float)) or not math.isfinite(gap) or gap < 0:
        raise ValueError('finite nonnegative gap_seconds required')
    if len(data['history']) > 10000:
        raise ValueError('at most 10000 records')
    roots, skipped, count = {}, 0, 0
    for record in data['history']:
        if not isinstance(record, dict) or not isinstance(record.get('events'), list):
            raise ValueError('record with events list required')
        root = record.get('path')
        if not isinstance(root, str) or not root:
            raise ValueError('root path required')
        raw = record.get('timestamp')
        stamp = None
        if raw is not None:
            if not isinstance(raw, str):
                raise ValueError('ISO timestamp required')
            stamp = datetime.fromisoformat(raw.replace('Z', '+00:00'))
            if stamp.tzinfo is None or stamp.utcoffset() is None:
                raise ValueError('aware timestamp required')
            stamp = stamp.astimezone(timezone.utc)
        for event in record['events']:
            count += 1
            if count > 100000:
                raise ValueError('at most 100000 events including legacy')
            if not isinstance(event, dict) or event.get('type') not in ('add', 'change', 'delete') or not isinstance(event.get('path'), str) or not event['path']:
                raise ValueError('typed file event with path required')
            if stamp is not None:
                roots.setdefault(root, []).append((stamp, event['type'], event['path']))
        if stamp is None:
            skipped += 1
    output = []
    for root, events in sorted(roots.items()):
        events.sort(key=lambda e: e[0])
        groups = []
        for event in events:
            if not groups or (event[0] - groups[-1][-1][0]).total_seconds() > gap:
                groups.append([])
            groups[-1].append(event)
        for group in groups:
            first, last = group[0][0], group[-1][0]
            output.append({'root': root, 'start': first.isoformat(), 'end': last.isoformat(),
                           'duration_seconds': (last - first).total_seconds(),
                           'events': len(group), 'distinct_paths': len({e[2] for e in group}),
                           'types': {kind: sum(e[1] == kind for e in group)
                                     for kind in ('add', 'change', 'delete')}})
    return {'sessions': output, 'skipped_legacy_records': skipped}


def selftest():
    def rec(second, kind='change', path='/x/a', root='/x'):
        return {'path': root, 'timestamp': '2026-12-31T12:00:' + second + 'Z',
                'events': [{'type': kind, 'path': path}]}
    rows = [rec('10', 'delete'), rec('00', 'add'), rec('05'), rec('16'), rec('05', root='/y')]
    r = run({'history': rows})
    assert len(r['sessions']) == 3
    first = r['sessions'][0]
    assert first['events'] == 3 and first['duration_seconds'] == 10
    assert first['distinct_paths'] == 1 and first['types'] == {'add': 1, 'change': 1, 'delete': 1}
    assert run({'history': rows, 'gap_seconds': 0})['sessions'][0]['events'] == 1
    same = rec('00'); same['timestamp'] = '2026-12-31T13:00:00+01:00'
    assert run({'history': [rec('00'), same], 'gap_seconds': 0})['sessions'][0]['events'] == 2
    legacy = {'path': '/x', 'events': []}
    assert run({'history': [legacy]}) == {'sessions': [], 'skipped_legacy_records': 1}
    assert run({'history': []})['sessions'] == []
    for bad in ({}, {'history': [], 'gap_seconds': True}, {'history': [], 'gap_seconds': float('nan')},
                {'history': [dict(rec('00'), timestamp='2026-12-31')]},
                {'history': [dict(legacy, events=[{'type': 'rename', 'path': 'x'}])]}):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid history accepted')
    print('PASS: watch_burst_sessions (inclusive/zero gap, chaining, sorting, roots, offsets, legacy, errors)')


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
  
