"""DHUN companion: duration-weighted symbolic MIDI pitch-class profile.
Input: {"notes":[{"midi":60,"beats":2},{"midi":67,"beats":1}]}.
run(data) returns 12 bins (C=0), fractions, total note-beats, dominant classes.
Polyphonic events contribute independently; this is note occupancy weight,
not timeline union, key detection, chord assignment or audio pitch analysis.
Empty input: zero bins, null fractions, no dominant classes. Exact float ties.
<=4096 notes; integer MIDI 0..127; finite beats (0,1024]. Stdlib/offline;
no writes/network. JSON file <=1000000 chars. Invalid input/I/O: exit 2.
Usage: python3 skills/bijli/dhun_pitch_profile.py input.json | --test
"""
import json
import math


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    notes = data.get('notes')
    if not isinstance(notes, list) or len(notes) > 4096:
        raise ValueError('notes list <=4096 required')
    bins = [0.0] * 12
    for note in notes:
        if not isinstance(note, dict):
            raise ValueError('note object required')
        midi, beats = note.get('midi'), note.get('beats')
        if type(midi) is not int or not 0 <= midi <= 127:
            raise ValueError('integer MIDI 0..127 required')
        if type(beats) not in (int, float) or not math.isfinite(beats) or not 0 < beats <= 1024:
            raise ValueError('finite beats in (0,1024] required')
        bins[midi % 12] += beats
    total = sum(bins)
    top = max(bins)
    return {'note_beats': total, 'bins': bins,
            'fractions': [value / total for value in bins] if total else None,
            'dominant': [i for i, value in enumerate(bins) if value == top] if total else []}


def selftest():
    data = {'notes': [{'midi': 60, 'beats': 2}, {'midi': 72, 'beats': 1},
                      {'midi': 67, 'beats': 1}]}
    out = run(data)
    assert out['bins'][0] == 3 and out['bins'][7] == 1
    assert out['note_beats'] == 4 and out['fractions'][0] == .75
    assert out['dominant'] == [0] and len(data['notes']) == 3
    assert run({'notes': []}) == {'note_beats': 0, 'bins': [0.0]*12, 'fractions': None, 'dominant': []}
    assert run({'notes': [{'midi': 0, 'beats': .5}, {'midi': 127, 'beats': .5}]})['dominant'] == [0, 7]
    shifted = run({'notes': [{'midi': 61, 'beats': 2}, {'midi': 73, 'beats': 1}, {'midi': 68, 'beats': 1}]})
    assert shifted['bins'] == out['bins'][-1:] + out['bins'][:-1]
    for bad in [{}, [], {'notes': [None]}, {'notes': [{}]}, {'notes': [dict(midi=True, beats=1)]},
                {'notes': [dict(midi=128, beats=1)]}, {'notes': [dict(midi=60, beats=0)]},
                {'notes': [dict(midi=60, beats=float('nan'))]},
                {'notes': [dict(midi=60, beats=True)]}, {'notes': [{}]*4097}]:
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')


def main():
    import sys
    try:
        if sys.argv[1:] == ['--test']:
            selftest()
            print('PASS')
            return
        if len(sys.argv) != 2:
            raise ValueError('usage: script.py input.json | --test')
        with open(sys.argv[1], encoding='utf-8') as source:
            raw = source.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('JSON exceeds 1000000 characters')
        print(json.dumps(run(json.loads(raw)), ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2)


if __name__ == '__main__':
    main()
    
