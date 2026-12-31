"""WATCH companion: audit observation cadence, not change-event bursts.
Usage: python3 skills/toofan/watch_poll_gaps.py < polls.json ; --test
Input: {max_gap_seconds: positive finite number, polls:
[{root: str, timestamp: timezone-aware ISO datetime, ok: bool}]}.
Caller must explicitly record successful AND failed polling attempts; WATCH
history alone is insufficient (absence of changes is not absence of polling).
Per exact root: stable UTC ordering, failed positions, duplicate-success times,
and strictly-over-limit gaps between successful observations. Failed attempts
never close a gap. No coverage inferred outside first/last success, no proof
of missed events. No network, filesystem access or hooks. Stdlib; <=10000 polls.
"""
import argparse
from datetime import datetime, timezone
import json
import math
import sys


def stamp(value):
    if not isinstance(value, str):
        raise ValueError('aware ISO datetime required')
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError('timezone required')
    return dt.astimezone(timezone.utc)


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    gap = data.get('max_gap_seconds')
    if isinstance(gap, bool) or not isinstance(gap, (int, float)) or not math.isfinite(gap) or gap <= 0:
        raise ValueError('positive finite max_gap_seconds required')
    rows = data.get('polls')
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError('polls list of at most 10000 required')
    groups = {}
    for pos, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError('poll object required')
        root = row.get('root')
        if not isinstance(root, str) or not root.strip() or len(root) > 4000 or type(row.get('ok')) is not bool:
            raise ValueError('root and explicit boolean ok required')
        groups.setdefault(root, []).append((stamp(row.get('timestamp')), pos, row['ok']))
    out = []
    for root, observations in sorted(groups.items()):
        observations.sort(key=lambda item: item[0])
        successes = [(dt, pos) for dt, pos, ok in observations if ok]
        failed = [pos for dt, pos, ok in observations if not ok]
        gaps, duplicates, longest = [], [], None
        for (start, sp), (end, ep) in zip(successes, successes[1:]):
            seconds = (end - start).total_seconds()
            longest = seconds if longest is None else max(longest, seconds)
            if seconds == 0:
                duplicates.append(ep)
            if seconds > gap:
                gaps.append({'from_position': sp, 'to_position': ep, 'seconds': seconds,
                             'excess_seconds': seconds - gap})
        out.append({'root': root, 'successful_polls': len(successes),
                    'failed_positions': failed, 'duplicate_success_positions': duplicates,
                    'longest_gap_seconds': longest, 'over_limit_gaps': gaps})
    return {'roots': out}


def selftest():
    def poll(second, ok=True, root='/demo'):
        return {'root': root, 'timestamp': '2026-12-31T12:00:%02dZ' % second, 'ok': ok}
    def sample(rows, gap=5):
        return {'max_gap_seconds': gap, 'polls': rows}
    r = run(sample([poll(12), poll(0), poll(5), poll(9, False), poll(5)]))['roots'][0]
    assert r['successful_polls'] == 4 and r['failed_positions'] == [4]
    assert r['duplicate_success_positions'] == [5] and r['longest_gap_seconds'] == 7
    assert r['over_limit_gaps'] == [{'from_position': 5, 'to_position': 1, 'seconds': 7.0, 'excess_seconds': 2.0}]
    assert not run(sample([poll(0), poll(5)]))['roots'][0]['over_limit_gaps']
    r = run(sample([poll(0), dict(poll(0), timestamp='2026-12-31T13:00:00+01:00'), poll(1, False, '/other')]))
    assert r['roots'][0]['duplicate_success_positions'] == [2]
    assert r['roots'][1]['longest_gap_seconds'] is None
    assert run(sample([])) == {'roots': []}
    for data in (None, {}, sample([], True), sample([], 0), sample([], float('inf')),
                 sample([dict(poll(0), ok=1)]), sample([dict(poll(0), timestamp='2026-12-31T12:00:00')])):
        try:
            run(data)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid poll accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS: ' + __file__.rsplit('/', 1)[-1])
        return 0
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, TypeError, OverflowError) as exc:
        print('Invalid input: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
