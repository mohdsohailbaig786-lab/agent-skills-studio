"""DHUN polyrhythm rendezvous: integer pulse tracks in one shared cycle.
run({"pulses":[3,4],"cycles":2,"cycle_seconds":2}). Each track starts at zero;
tick grid is LCM(pulses), exact event/coincidence ticks; time is approximate.
Cycle is half-open: final endpoint is not emitted. Duplicate pulse counts are
separate tracks (identified by input index). No Euclidean pulse selection,
phase offsets, swing, tempo inference, samples or sound generation.
1..8 tracks, 1..64 pulses each, 1..32 cycles; LCM capped at 65536 ticks.
python dhun_polyrhythm.py input.json or --test. Standard library, offline.
"""
import json
import math


def integer(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError('expected bounded integer')
    return value


def run(data):
    if not isinstance(data, dict):
        raise ValueError('expected object')
    pulses = data.get('pulses')
    if not isinstance(pulses, list) or not 1 <= len(pulses) <= 8:
        raise ValueError('pulses must contain 1..8 tracks')
    pulses = [integer(p, 1, 64) for p in pulses]
    cycles = integer(data.get('cycles', 1), 1, 32)
    seconds = data.get('cycle_seconds', 1)
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or not 0 < seconds <= 3600:
        raise ValueError('cycle_seconds must be finite in (0,3600]')
    ticks = math.lcm(*pulses)
    if ticks > 65536:
        raise ValueError('LCM grid exceeds 65536 ticks per cycle')
    events = {}
    for track, count in enumerate(pulses):
        stride = ticks // count
        for cycle in range(cycles):
            for pulse in range(count):
                tick = cycle*ticks + pulse*stride
                events.setdefault(tick, []).append(track)
    rows = [{'tick': tick, 'seconds': tick/ticks*seconds, 'tracks': events[tick]}
            for tick in sorted(events)]
    return {'ticks_per_cycle': ticks, 'end_tick': ticks*cycles,
            'duration_seconds': cycles*seconds, 'events': rows,
            'coincidence_ticks': [r['tick'] for r in rows if len(r['tracks']) > 1],
            'all_track_ticks': [r['tick'] for r in rows if len(r['tracks']) == len(pulses)]}


def selftest():
    d = {'pulses': [3, 4], 'cycles': 2, 'cycle_seconds': 2}
    saved = json.dumps(d)
    r = run(d)
    assert r['ticks_per_cycle'] == 12 and r['end_tick'] == 24
    assert [e['tick'] for e in r['events']] == [0,3,4,6,8,9,12,15,16,18,20,21]
    assert r['coincidence_ticks'] == [0,12] and r['all_track_ticks'] == [0,12]
    assert r['events'][1]['seconds'] == 0.5 and json.dumps(d) == saved
    r = run({'pulses': [2,4,4]})
    assert r['coincidence_ticks'] == [0,1,2,3] and r['all_track_ticks'] == [0,2]
    assert run({'pulses': [1]})['events'] == [{'tick':0,'seconds':0.0,'tracks':[0]}]
    assert run({'pulses':[64], 'cycles':32})['end_tick'] == 2048
    for bad in [None, {}, {'pulses':[]}, {'pulses':[True]}, {'pulses':[1.5]},
                {'pulses':[0]}, {'pulses':[65]}, {'pulses':[1]*9},
                {'pulses':[61,59,53]}, {'pulses':[2], 'cycles':0},
                {'pulses':[2], 'cycles':True}, {'pulses':[2], 'cycle_seconds':0},
                {'pulses':[2], 'cycle_seconds':float('inf')}]:
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')

def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', nargs='?')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS ' + __file__)
        return
    if not args.input:
        parser.error('provide input.json or --test')
    try:
        with open(args.input, encoding='utf-8') as stream:
            raw = stream.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('JSON exceeds 1000000 characters')
        print(json.dumps(run(json.loads(raw)), ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        parser.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
