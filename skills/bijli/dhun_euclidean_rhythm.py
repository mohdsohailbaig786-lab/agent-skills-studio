"""DHUN companion: distribute pulses evenly on a cyclic step grid.
Usage: python3 skills/bijli/dhun_euclidean_rhythm.py input.json | --test
Input: {"steps":8,"pulses":3,"rotation":0}; steps 1..1024,
pulses 0..steps, rotation integer -1000000..1000000 (positive = right).
Output: binary pattern, zero-based onset steps, cyclic inter-onset gaps.
Method: modular accumulator, first unrotated step is a hit when pulses>0.
Equivalent rhythms can differ by rotation from other Euclidean conventions.
No tempo, WAV, melody, timing inference, randomization or network. Stdlib only.
Invalid/missing/boolean/noninteger input or I/O error: stderr, exit 2.
JSON <=1000000 characters; import has no I/O; no output files are written.
"""
import json
from pathlib import Path
import sys


def _integer(value, name, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(name + ' must be an integer in range')
    return value


def rhythm(data):
    if not isinstance(data, dict):
        raise ValueError('expected an object')
    steps = _integer(data.get('steps'), 'steps', 1, 1024)
    pulses = _integer(data.get('pulses'), 'pulses', 0, steps)
    rotation = _integer(data.get('rotation', 0), 'rotation', -1000000, 1000000)
    base = [int((i * pulses) % steps < pulses) for i in range(steps)]
    offset = rotation % steps
    pattern = base[-offset:] + base[:-offset] if offset else base
    onsets = [i for i, value in enumerate(pattern) if value]
    gaps = ([onsets[i + 1] - onsets[i] for i in range(len(onsets) - 1)]
            + [steps - onsets[-1] + onsets[0]]) if onsets else []
    return {'steps': steps, 'pulses': pulses, 'rotation': offset,
            'pattern': pattern, 'onsets': onsets, 'cyclic_gaps': gaps}


def selftest():
    result = rhythm({'steps': 8, 'pulses': 3})
    assert result['pattern'] == [1, 0, 0, 1, 0, 0, 1, 0]
    assert result['onsets'] == [0, 3, 6] and result['cyclic_gaps'] == [3, 3, 2]
    assert rhythm({'steps': 8, 'pulses': 3, 'rotation': 1})['onsets'] == [1, 4, 7]
    assert rhythm({'steps': 8, 'pulses': 3, 'rotation': -1})['onsets'] == [2, 5, 7]
    assert rhythm({'steps': 1, 'pulses': 0})['cyclic_gaps'] == []
    assert rhythm({'steps': 1, 'pulses': 1})['cyclic_gaps'] == [1]
    assert len(rhythm({'steps': 1024, 'pulses': 1024})['onsets']) == 1024
    for steps in range(1, 33):
        for pulses in range(steps + 1):
            r = rhythm({'steps': steps, 'pulses': pulses, 'rotation': -17})
            assert len(r['pattern']) == steps and sum(r['pattern']) == pulses
            if pulses:
                gaps = r['cyclic_gaps']
                assert sum(gaps) == steps and max(gaps) - min(gaps) <= 1
    invalid = [None, {}, {'steps': 4}, {'steps': 0, 'pulses': 0},
               {'steps': 1025, 'pulses': 1}, {'steps': 4, 'pulses': 5}]
    for key in ['steps', 'pulses', 'rotation']:
        for value in [None, True, 1.0, '1', float('nan'), -1000001, 1000001]:
            d = {'steps': 4, 'pulses': 2, 'rotation': 0}
            d[key] = value
            invalid.append(d)
    for data in invalid:
        try:
            rhythm(data)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('dhun_euclidean_rhythm: PASS (normal, cyclic/edge invariants, adhura/invalid)')


def main():
    if sys.argv[1:] == ['--test']:
        selftest()
        return
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: dhun_euclidean_rhythm.py input.json | --test')
        with Path(sys.argv[1]).open(encoding='utf-8') as source:
            raw = source.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('JSON too large')
        print(json.dumps(rhythm(json.loads(raw)), allow_nan=False))
    except (ValueError, OSError, RecursionError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
