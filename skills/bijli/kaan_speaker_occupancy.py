"""KAAN companion: overlap occupancy audit for supplied diarization segments.
Usage: python3 skills/bijli/kaan_speaker_occupancy.py input.json or --test.
Example: {"duration":4,"segments":[{"speaker":"A","start":0,"end":3},
{"speaker":"B","start":2,"end":4}]}.
Output seconds: silence, exactly_one, overlap (>=2 DISTINCT speakers),
speech_union, per_speaker union, max_simultaneous. Same-speaker duplicates
and self-overlap count once; touching half-open [start,end) intervals do
not overlap. Unsorted input accepted. Finite duration in (0,86400], up to
4096 segments, nonblank speaker labels <=128 chars; 0<=start<end<=duration.
No diarization/recognition, identity inference, turn count, DER or scoring
against reference. Caller supplies labels/times; no rounding, approximate
binary floats. Offline stdlib, no network/writes/import side effects.
CLI UTF-8 JSON <=1M chars, errors/missing input or I/O exit 2.
"""
import json
import math


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError('finite number required')
    return value


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    duration = number(data.get('duration'))
    if not 0 < duration <= 86400:
        raise ValueError('duration must be in (0,86400]')
    segments = data.get('segments')
    if not isinstance(segments, list) or len(segments) > 4096:
        raise ValueError('segments list required, max 4096')
    events, totals = {0: [], duration: []}, {}
    for segment in segments:
        if not isinstance(segment, dict):
            raise ValueError('segment object required')
        label = segment['speaker']
        if not isinstance(label, str) or not label.strip() or len(label) > 128:
            raise ValueError('nonblank speaker string required')
        start, end = number(segment['start']), number(segment['end'])
        if not 0 <= start < end <= duration:
            raise ValueError('segment outside duration or empty/reversed')
        totals.setdefault(label, 0)
        events.setdefault(start, []).append((label, 1))
        events.setdefault(end, []).append((label, -1))
    active, counts = {}, [0, 0, 0]
    maximum = 0
    times = sorted(events)
    for i, time in enumerate(times[:-1]):
        for label, delta in events[time]:
            active[label] = active.get(label, 0) + delta
            if active[label] == 0:
                del active[label]
        span = times[i+1] - time
        speakers = len(active)
        counts[min(speakers, 2)] += span
        maximum = max(maximum, speakers)
        for label in active:
            totals[label] += span
    return {'silence': counts[0], 'exactly_one': counts[1], 'overlap': counts[2],
            'speech_union': counts[1]+counts[2], 'per_speaker': totals,
            'max_simultaneous': maximum}


def selftest():
    def s(who, start, end):
        return dict(speaker=who, start=start, end=end)
    r = run({'duration': 6, 'segments': [s('B',2,4), s('A',0,3), s('A',1,3)]})
    assert r == dict(silence=2, exactly_one=3, overlap=1, speech_union=4,
                     per_speaker={'B':2, 'A':3}, max_simultaneous=2)
    r = run({'duration':2, 'segments':[s('سلام',0,1), s('B',1,2)]})
    assert r['overlap'] == 0 and r['max_simultaneous'] == 1
    assert run({'duration':2, 'segments':[]})['silence'] == 2
    r = run({'duration':1, 'segments':[s('A',0,1)]*4096})
    assert r['per_speaker'] == {'A':1} and r['max_simultaneous'] == 1
    for data in ({}, {'duration':True, 'segments':[]}, {'duration':float('inf'), 'segments':[]},
                 {'duration':1, 'segments':[s('A',0,0)]}, {'duration':1, 'segments':[s('A',-1,1)]},
                 {'duration':1, 'segments':[s('',0,1)]}, {'duration':1, 'segments':[{}]},
                 {'duration':1, 'segments':[s('A',0,2)]}, {'duration':1,'segments':[s('A',0,1)]*4097}):
        try:
            run(data)
        except (ValueError, KeyError):
            pass
        else:
            raise AssertionError('invalid input accepted')

def main():
    import argparse
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', nargs='?')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS: normal, messy, adhura')
        return
    if not args.input:
        parser.error('input JSON path required')
    try:
        with open(args.input, encoding='utf-8') as stream:
            raw = stream.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('JSON exceeds 1000000 characters')
        print(json.dumps(run(json.loads(raw)), ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print('error: ' + str(exc), file=sys.stderr)
        sys.exit(2)

if __name__ == '__main__':
    main()
  
