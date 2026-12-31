"""WATCH companion: audit saved file-event lifecycle consistency.
Usage: python3 skills/toofan/watch_lifecycle_audit.py < history-envelope.json
Input: {history: Watcher.history(), initial?: [{root, path, present: bool}]}.
Processes supplied history/event order, NOT timestamps; caller must supply a
chronological history. Exact root/path pairs are isolated, with no path cleanup.
Unknown initial state is not absence: first change/delete can be legitimate.
Flags add-while-present and change/delete-while-absent after known observations.
Every event resynchronizes inferred state, even when anomalous. No filesystem,
hooks, polling, rename inference, state writes or proof that events were lost.
Offline stdlib; --test; malformed input exits 2. Max 10000 history records and
100000 events/initial entries. Trusted-size inputs; paths can be private.
"""
import argparse
import json
import sys


def name(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 4000:
        raise ValueError('nonblank root/path text of at most 4000 characters required')
    return value


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    history, initial = data.get('history'), data.get('initial', [])
    if not isinstance(history, list) or len(history) > 10000:
        raise ValueError('at most 10000 history records required')
    if not isinstance(initial, list) or len(initial) > 100000:
        raise ValueError('at most 100000 initial states required')
    states = {}
    for row in initial:
        if not isinstance(row, dict) or type(row.get('present')) is not bool:
            raise ValueError('initial state requires root, path and boolean present')
        key = (name(row.get('root')), name(row.get('path')))
        if key in states:
            raise ValueError('duplicate initial root/path')
        states[key] = row['present']
    anomalies, unknown, count = [], [], 0
    for ri, record in enumerate(history, 1):
        if not isinstance(record, dict):
            raise ValueError('history object required')
        root = name(record.get('path'))
        events = record.get('events')
        if not isinstance(events, list):
            raise ValueError('events list required; legacy records need explicit conversion')
        count += len(events)
        if count > 100000:
            raise ValueError('at most 100000 events')
        for ei, event in enumerate(events, 1):
            if not isinstance(event, dict) or event.get('type') not in ('add', 'change', 'delete'):
                raise ValueError('event type must be add, change or delete')
            path, kind = name(event.get('path')), event['type']
            key = (root, path)
            before = states.get(key)
            ref = {'record': ri, 'event': ei, 'root': root, 'path': path, 'type': kind}
            if before is None:
                unknown.append(ref)
            elif (kind == 'add' and before) or (kind != 'add' and not before):
                anomalies.append(dict(ref, reason='add_while_present' if before else kind + '_while_absent'))
            states[key] = kind != 'delete'
    return {'events': count, 'unknown_before': unknown, 'anomalies': anomalies,
            'final': [{'root': root, 'path': path, 'present': present}
                      for (root, path), present in sorted(states.items())],
            'basis': 'supplied order; inferred state resynchronizes after every event'}


def selftest():
    def record(*kinds, root='/r', path='/r/a'):
        return {'path': root, 'events': [{'type': k, 'path': path} for k in kinds]}
    result = run({'history': [record('add', 'change', 'delete', 'add')]})
    assert result['events'] == 4 and not result['anomalies']
    assert len(result['unknown_before']) == 1 and result['final'][0]['present']
    data = {'history': [record('change', 'add', 'delete', 'change', 'delete', 'delete')]}
    result = run(data)
    assert [r['reason'] for r in result['anomalies']] == ['add_while_present', 'change_while_absent', 'delete_while_absent']
    assert [r['event'] for r in result['anomalies']] == [2, 4, 6]
    assert len(result['unknown_before']) == 1 and data['history'][0]['events'][0]['type'] == 'change'
    result = run({'initial': [{'root': '/r', 'path': '/r/a', 'present': False}],
                  'history': [record('delete'), record('delete', root='/other')]})
    assert len(result['anomalies']) == 1 and len(result['unknown_before']) == 1
    assert len(result['final']) == 2
    assert not run({'history': [record('delete')]})['anomalies']
    assert run({'history': []})['final'] == []
    for bad in ({}, [], {'history': [{}]}, {'history': [record('modify')]},
                {'history': [], 'initial': [{'root': '/r', 'path': 'x', 'present': 0}]},
                {'history': [], 'initial': [{'root': '/r', 'path': 'x', 'present': True}] * 2},
                {'history': [{'path': '/r', 'events': [{'type': 'add', 'path': ''}]}]}):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        print('PASS ' + __file__.rsplit('/', 1)[-1])
        return 0
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, TypeError, OverflowError) as exc:
        print('Invalid input: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
  
