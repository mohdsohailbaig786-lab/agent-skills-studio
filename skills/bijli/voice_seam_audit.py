"""VOICE splice seam audit: explicit mono samples and proposed cut indices.
run({"samples":[0,0,0.8,0.8],"cuts":[2],"threshold":0.1,"window":2}).
Cuts are boundaries before samples[cut]; order and duplicates preserved.
Reports amplitude jump, adjacent slopes and local mean DC jump. A risky flag
means abs(jump)>threshold, not proven audibility. Does not edit or decode audio.
Finite normalized samples only; <=100000 samples, <=4096 cuts, window 1..1024.
JSON CLI: python voice_seam_audit.py input.json; --test runs offline selftests.
"""
import json
import math


def number(value, low, high):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError('expected finite number in range')
    return float(value)


def run(data):
    if not isinstance(data, dict):
        raise ValueError('expected object')
    samples, cuts = data.get('samples'), data.get('cuts')
    if not isinstance(samples, list) or not 2 <= len(samples) <= 100000:
        raise ValueError('samples length must be 2..100000')
    samples = [number(x, -1, 1) for x in samples]
    if not isinstance(cuts, list) or len(cuts) > 4096:
        raise ValueError('cuts must be a list of at most 4096 integers')
    window = data.get('window', 32)
    if type(window) is not int or not 1 <= window <= 1024:
        raise ValueError('window must be integer 1..1024')
    threshold = number(data.get('threshold', 0.1), 0, 2)
    rows = []
    for cut in cuts:
        if type(cut) is not int or not 1 <= cut < len(samples):
            raise ValueError('cut must be an interior integer boundary')
        jump = samples[cut] - samples[cut - 1]
        left = samples[cut - 1] - samples[cut - 2] if cut >= 2 else None
        right = samples[cut + 1] - samples[cut] if cut + 1 < len(samples) else None
        a, b = samples[max(0, cut-window):cut], samples[cut:cut+window]
        rows.append({'cut': cut, 'jump': jump, 'left_slope': left,
                     'right_slope': right,
                     'slope_change': None if left is None or right is None else right-left,
                     'window_dc_jump': math.fsum(b)/len(b)-math.fsum(a)/len(a),
                     'risky': abs(jump) > threshold})
    return {'seams': rows, 'risky_count': sum(row['risky'] for row in rows)}


def selftest():
    d = {'samples': [0, 0, 0.8, 0.8], 'cuts': [2, 1, 2], 'window': 2}
    saved = json.dumps(d)
    r = run(d)
    assert r['risky_count'] == 2 and r['seams'][0]['window_dc_jump'] == 0.8
    assert r['seams'][1]['left_slope'] is None
    assert json.dumps(d) == saved
    r = run({'samples': [-1, 1], 'cuts': [1], 'threshold': 2})
    assert not r['seams'][0]['risky'] and r['seams'][0]['right_slope'] is None
    r = run({'samples': [0, 0.25, 0.5, 0.75], 'cuts': [2]})
    assert r['seams'][0]['slope_change'] == 0
    assert run({'samples': [0, 0], 'cuts': []})['seams'] == []
    for bad in [None, {}, {'samples': [0, True], 'cuts': []},
                {'samples': [0, float('nan')], 'cuts': []},
                {'samples': [0, 0], 'cuts': [0]},
                {'samples': [0, 0], 'cuts': [True]},
                {'samples': [0, 0], 'cuts': [2]},
                {'samples': [0, 0], 'cuts': [], 'window': 0},
                {'samples': [0, 0], 'cuts': [], 'threshold': -1}]:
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
