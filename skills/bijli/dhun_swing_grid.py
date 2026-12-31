"""DHUN companion: paired subdivision swing timing, not a music synthesizer.
Usage: python3 skills/bijli/dhun_swing_grid.py input.json | --test
Input: {"pairs":2,"bpm":120,"ratio":2,"sample_rate":48000}.
Each pair spans one quarter-note beat: onset at beat k and k+ratio/(1+ratio).
Output: beat/second/sample onsets, pair durations and total end marker.
Samples rounded independently half-up. ratio=1 means straight eighths.
Bounds: pairs integer 1..1024, BPM finite 30..300, first/second ratio finite
1..4, integer sample_rate 8000..192000 (default 48000). No humanization,
tempo map, audio rendering, onset detection or quantization of existing music.
Invalid/missing data and I/O errors: stderr, exit 2. Python stdlib offline;
no network, dependencies, output writes or import-time I/O.
"""
import json
import math
from pathlib import Path
import sys


def analyze(data):
    if not isinstance(data, dict):
        raise ValueError('expected object')
    pairs, rate = data.get('pairs'), data.get('sample_rate', 48000)
    if type(pairs) is not int or not 1 <= pairs <= 1024:
        raise ValueError('pairs must be integer 1..1024')
    if type(rate) is not int or not 8000 <= rate <= 192000:
        raise ValueError('sample_rate must be integer 8000..192000')
    bpm, ratio = data.get('bpm', 120), data.get('ratio', 2)
    for name, value, low, high in [('bpm', bpm, 30, 300), ('ratio', ratio, 1, 4)]:
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not low <= value <= high or not math.isfinite(value)):
            raise ValueError(name + ' out of range')
    seconds_per_beat = 60 / bpm
    fraction = ratio / (1 + ratio)
    def marker(beat):
        seconds = beat * seconds_per_beat
        return {'beat': beat, 'seconds': seconds, 'sample': math.floor(seconds * rate + 0.5)}
    onsets = [marker(k + offset) for k in range(pairs) for offset in (0, fraction)]
    return {'onsets': onsets, 'end': marker(pairs), 'sample_rate': rate,
            'long_seconds': fraction * seconds_per_beat,
            'short_seconds': (1 - fraction) * seconds_per_beat}


def selftest():
    r = analyze({'pairs': 2, 'bpm': 120, 'ratio': 2})
    assert [m['sample'] for m in r['onsets']] == [0, 16000, 24000, 40000]
    assert r['end']['sample'] == 48000
    assert math.isclose(r['long_seconds'] / r['short_seconds'], 2)
    straight = analyze({'pairs': 2, 'ratio': 1, 'sample_rate': 8000})
    assert [m['sample'] for m in straight['onsets']] == [0, 2000, 4000, 6000]
    edge = analyze({'pairs': 1024, 'bpm': 30, 'ratio': 4, 'sample_rate': 192000})
    assert len(edge['onsets']) == 2048 and edge['end']['seconds'] == 2048
    r = analyze({'pairs': 10, 'bpm': 137, 'ratio': 1.7, 'sample_rate': 44100})
    assert all(a['sample'] < b['sample'] for a, b in zip(r['onsets'], r['onsets'][1:]))
    assert r['end']['sample'] == math.floor(10 * 60 / 137 * 44100 + 0.5)
    assert math.isclose(r['long_seconds'] + r['short_seconds'], 60 / 137)
    bad = [None, {}, {'pairs': 0}, {'pairs': 1025}, {'pairs': True}, {'pairs': 1.0}]
    for key, values in [('bpm', [True, 0, 301, None, '120', float('nan'), float('inf')]),
                        ('ratio', [False, 0.9, 4.1, None, float('nan')]),
                        ('sample_rate', [True, 7999, 192001, 8000.0, None])]:
        bad += [dict({'pairs': 1}, **{key: value}) for value in values]
    for item in bad:
        try:
            analyze(item)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('dhun_swing_grid: PASS (swing/straight, boundaries/rounding, invalid)')


def main():
    if sys.argv[1:] == ['--test']:
        selftest()
        return
    try:
        if len(sys.argv) != 2:
            raise ValueError('expected input.json or --test')
        with Path(sys.argv[1]).open(encoding='utf-8') as source:
            raw = source.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('JSON input exceeds 1000000 characters')
        print(json.dumps(analyze(json.loads(raw)), ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, RecursionError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
