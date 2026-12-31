"""DHUN companion: minimum-motion assignment between two fixed MIDI chords.
Usage: python3 skills/bijli/dhun_voice_leading.py input.json or --test.
Example: {"source":[60,64,67],"target":[69,65,62]}.
Both lists must have equal size 1..6, integer MIDI pitches 0..127.
Output: target pitches assigned in SOURCE order, signed semitone moves,
total absolute motion and largest leap. Minimize total, then largest leap,
then target-index permutation lexicographically (deterministic duplicates).
Exact exhaustive assignment, <=720 permutations. Not octave optimization,
chord recognition, progression planning, no-crossing constraint or synthesis.
The supplied register stays fixed; voice crossing is allowed. Stdlib/offline,
no I/O on import, no writes/network. CLI JSON <=1M chars, errors exit 2.
"""
import itertools
import json


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    source, target = data.get('source'), data.get('target')
    for chord in (source, target):
        if not isinstance(chord, list) or not 1 <= len(chord) <= 6:
            raise ValueError('chord must have 1..6 pitches')
        if any(type(p) is not int or not 0 <= p <= 127 for p in chord):
            raise ValueError('integer MIDI pitches 0..127 required')
    if len(source) != len(target):
        raise ValueError('equal chord sizes required')
    def cost(order):
        leaps = [abs(target[j] - source[i]) for i, j in enumerate(order)]
        return sum(leaps), max(leaps), order
    order = min(itertools.permutations(range(len(target))), key=cost)
    assigned = [target[j] for j in order]
    moves = [b-a for a, b in zip(source, assigned)]
    return {'assigned': assigned, 'target_indices': list(order), 'moves': moves,
            'total_motion': sum(map(abs, moves)), 'largest_leap': max(map(abs, moves))}


def selftest():
    r = run({'source': [60,64,67], 'target': [69,65,62]})
    assert r == dict(assigned=[62,65,69], target_indices=[2,1,0], moves=[2,1,2],
                     total_motion=5, largest_leap=2)
    assert run({'source': [60,60], 'target': [61,61]})['target_indices'] == [0,1]
    assert run({'source': [127], 'target': [0]})['moves'] == [-127]
    assert run({'source': [60]*6, 'target': [60]*6})['total_motion'] == 0
    # Same total cost, but the balanced assignment has smaller largest leap.
    assert run({'source': [0,1], 'target': [2,3]})['assigned'] == [2,3]
    for data in ({}, {'source': [], 'target': []}, {'source':[True], 'target':[1]},
                 {'source':[1.0], 'target':[1]}, {'source':[1], 'target':[128]},
                 {'source':[1], 'target':[1,2]}, {'source':[1]*7, 'target':[1]*7}):
        try:
            run(data)
        except ValueError:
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
    
