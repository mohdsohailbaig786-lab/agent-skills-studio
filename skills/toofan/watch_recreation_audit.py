"""WATCH companion: pair rapid delete->add events in saved history.
Usage: python3 skills/toofan/watch_recreation_audit.py < history.json
Input: {history: Watcher.history() list, window_seconds: nonnegative number}.
Output: same-root/path delete->add pairs within inclusive window; missing legacy
record timestamps counted separately. Each add consumes at most one last delete.
Events sort by aware ISO timestamp (UTC); tied events keep input order. Naive or
malformed timestamps and invalid events fail. Repeated deletes replace the pending
one. Changes do not pair; renames remain separate paths, never guessed as moves.
No file access, polling, hooks or state writes. Stdlib, offline --test; errors exit 2.
"""
import argparse
from datetime import datetime, timezone
import json
import math
import sys


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get('history'), list):
        raise ValueError('expected history list envelope')
    window = data.get('window_seconds', 5)
    if isinstance(window, bool) or not isinstance(window, (int, float)) or not math.isfinite(window) or window < 0:
        raise ValueError('window_seconds must be nonnegative finite number')
    if len(data['history']) > 10000:
        raise ValueError('at most 10000 history records')
    events, skipped = [], 0
    for record in data['history']:
        if not isinstance(record, dict) or not isinstance(record.get('events'), list):
            raise ValueError('history record with events list required')
        root = record.get('path')
        if not isinstance(root, str) or not root:
            raise ValueError('root path required')
        raw_stamp = record.get('timestamp')
        stamp = None
        if raw_stamp is not None:
            if not isinstance(raw_stamp, str):
                raise ValueError('ISO timestamp string required')
            stamp = datetime.fromisoformat(raw_stamp.replace('Z', '+00:00'))
            if stamp.tzinfo is None or stamp.utcoffset() is None:
                raise ValueError('timezone-aware timestamp required')
            stamp = stamp.astimezone(timezone.utc)
        for event in record['events']:
            if not isinstance(event, dict) or event.get('type') not in ('add', 'change', 'delete') or not isinstance(event.get('path'), str) or not event['path']:
                raise ValueError('valid typed file event required')
            if stamp is not None:
                events.append((stamp, root, event['path'], event['type']))
        if stamp is None:
            skipped += 1
        if len(events) > 100000:
            raise ValueError('at most 100000 timestamped events')
    events.sort(key=lambda event: event[0])
    pending, pairs = {}, []
    for stamp, root, path, kind in events:
        key = (root, path)
        if kind == 'delete':
            pending[key] = stamp
        elif kind == 'add':
            deleted = pending.pop(key, None)
            if deleted is not None:
                elapsed = (stamp - deleted).total_seconds()
                if elapsed <= window:
                    pairs.append({'root': root, 'path': path,
                                  'deleted_at': deleted.isoformat(),
                                  'readded_at': stamp.isoformat(), 'seconds': elapsed})
    return {'rapid_recreations': pairs, 'legacy_records_skipped': skipped,
            'window_seconds': window, 'timestamped_events': len(events)}


def selftest():
    def rec(stamp, kind, path='/x', root='/r'):
        return {'path': root, 'timestamp': stamp, 'events': [{'type': kind, 'path': path}]}
    start, end = '2026-12-31T12:00:00Z', '2026-12-31T17:30:05+05:30'
    rows = [rec(start, 'delete'), rec(end, 'add')]
    result = run({'history': list(reversed(rows)), 'window_seconds': 5})
    assert result['rapid_recreations'][0]['seconds'] == 5
    assert run({'history': rows, 'window_seconds': 4})['rapid_recreations'] == []
    assert len(run({'history': rows + [rec(end, 'add')]})['rapid_recreations']) == 1
    assert run({'history': [rows[0], rec(end, 'add', root='/other')]})['rapid_recreations'] == []
    assert run({'history': [rec(None, 'add')]})['legacy_records_skipped'] == 1
    assert run({'history': []})['timestamped_events'] == 0
    assert run({'history': [rec(start, 'delete'), rec(start, 'add')], 'window_seconds': 0})['rapid_recreations'][0]['seconds'] == 0
    for bad in ({}, {'history': rows, 'window_seconds': True}, {'history': [rec('2026-12-31', 'add')]}, {'history': [rec(start, 'rename')]}):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('PASS: watch_recreation_audit (boundary, offsets, sorting, isolation, legacy, errors)')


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
