"""KAAN companion: audit supplied word-confidence calibration, not recognition.
Usage: python3 skills/bijli/kaan_confidence_audit.py input.json | --test
Input: {"observations":[{"confidence":0.8,"correct":true}],"bins":10}.
Correctness labels must be supplied by an evaluator, not inferred from ASR.
Output: mean confidence, accuracy, binary Brier score and equal-width expected
calibration error (ECE), plus counts/means per bin. Empty bins have null means;
empty input has null aggregate scores. Bins are [i/B,(i+1)/B), last includes 1.
Bounds: <=10000 observations; bins integer 1..100. Confidence finite 0..1;
correct must be a JSON boolean. Brier/ECE in [0,1]; lower does not prove quality.
No model fitting/recalibration, transcript alignment, WER or confidence creation.
Invalid/missing data and I/O errors: stderr, exit 2. Offline stdlib only,
no network, dependencies, output writes or import-time I/O.
"""
import json
import math
from pathlib import Path
import sys


def analyze(data):
    if not isinstance(data, dict):
        raise ValueError('expected object')
    observations, bins = data.get('observations'), data.get('bins', 10)
    if not isinstance(observations, list) or len(observations) > 10000:
        raise ValueError('observations must be list of at most 10000')
    if type(bins) is not int or not 1 <= bins <= 100:
        raise ValueError('bins must be integer 1..100')
    groups = [[] for _ in range(bins)]
    values = []
    for row in observations:
        if not isinstance(row, dict) or type(row.get('correct')) is not bool:
            raise ValueError('each observation needs boolean correct')
        confidence = row.get('confidence')
        if (isinstance(confidence, bool) or not isinstance(confidence, (int, float))
                or not 0 <= confidence <= 1 or not math.isfinite(confidence)):
            raise ValueError('confidence must be finite 0..1')
        pair = (confidence, int(row['correct']))
        values.append(pair)
        groups[min(bins - 1, int(confidence * bins))].append(pair)
    rows, error = [], 0.0
    for i, group in enumerate(groups):
        count = len(group)
        confidence = math.fsum(c for c, y in group) / count if count else None
        accuracy = sum(y for c, y in group) / count if count else None
        if count:
            error += count * abs(confidence - accuracy)
        rows.append({'index': i, 'lower': i / bins, 'upper': (i + 1) / bins,
                     'count': count, 'mean_confidence': confidence, 'accuracy': accuracy})
    count = len(values)
    return {'count': count, 'bins': rows,
            'mean_confidence': math.fsum(c for c, y in values) / count if count else None,
            'accuracy': sum(y for c, y in values) / count if count else None,
            'brier': math.fsum((c - y) ** 2 for c, y in values) / count if count else None,
            'ece': error / count if count else None}


def selftest():
    def obs(c, y):
        return {'confidence': c, 'correct': y}
    r = analyze({'observations': [obs(0, False), obs(1, True)]})
    assert r['brier'] == r['ece'] == 0 and r['accuracy'] == 0.5
    r = analyze({'observations': [obs(1, False), obs(0, True)], 'bins': 2})
    assert r['brier'] == r['ece'] == 1
    r = analyze({'observations': [obs(0.5, True), obs(0.5, False)], 'bins': 2})
    assert r['ece'] == 0 and r['brier'] == 0.25
    assert [b['count'] for b in r['bins']] == [0, 2]
    assert r['bins'][0]['accuracy'] is None
    r = analyze({'observations': [obs(0.25, False), obs(0.75, True)], 'bins': 4})
    assert [b['count'] for b in r['bins']] == [0, 1, 0, 1]
    assert r['brier'] == 0.0625 and r['ece'] == 0.25
    assert analyze({'observations': []})['brier'] is None
    assert analyze({'observations': [obs(1, True)] * 10000, 'bins': 100})['count'] == 10000
    bad = [None, {}, {'observations': {}}, {'observations': [None]},
           {'observations': [obs(0.5, 1)]}, {'observations': [{}]},
           {'observations': [obs(0.5, True)] * 10001}]
    bad += [{'observations': [obs(v, True)]} for v in [True, -0.1, 1.1, None, '0.5', float('nan'), float('inf')]]
    bad += [{'observations': [], 'bins': v} for v in [True, 0, 101, 2.0, None]]
    for item in bad:
        try:
            analyze(item)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('kaan_confidence_audit: PASS (perfect/wrong/calibrated, empty/bounds, invalid)')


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
