"""VOICE companion: choose eligible narration takes from caller-supplied metrics.
Usage: python3 skills/bijli/voice_take_selector.py input.json (or --test).
Input: {"takes":[{"cue":"intro","id":"t1","clipped":0,"noise":0.1,
"duration":2}],"max_noise":0.2,"max_clipped":0}.
Up to 1024 takes; cue/id nonempty <=128 chars, ids globally unique.
clipped integer 0..1000000; noise finite 0..1; duration finite (0,3600].
Defaults max_noise=.2, max_clipped=0. Unknown keys ignored.
Output: cue order preserved; eligible IDs ranked by noise, clipped count,
then input order. Selected ID is null when no take qualifies; reasons retained.
Duration is reported, not ranked. No audio analysis, synthesis, subjective
quality estimate or actual comp/edit. Supplied noise is a normalized score,
NOT dBFS/SNR. Offline stdlib, no writes/network/import side effects.
Bad/missing input or I/O exits 2. Independent tests need no recordings.
"""
import json
import math


def number(x, low, high):
    if type(x) not in (int, float) or not math.isfinite(x) or not low <= x <= high:
        raise ValueError('invalid finite metric')
    return x


def integer(x):
    if type(x) is not int or not 0 <= x <= 1000000:
        raise ValueError('invalid clipped count')
    return x


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    takes = data.get('takes')
    if not isinstance(takes, list) or len(takes) > 1024:
        raise ValueError('takes list required; max 1024')
    cap = number(data.get('max_noise', .2), 0, 1)
    clipcap = integer(data.get('max_clipped', 0))
    groups, ids = {}, set()
    for index, take in enumerate(takes):
        if not isinstance(take, dict):
            raise ValueError('take object required')
        cue, ident = take['cue'], take['id']
        if any(not isinstance(s, str) or not s.strip() or len(s) > 128 for s in (cue, ident)):
            raise ValueError('nonempty cue/id strings required')
        if ident in ids:
            raise ValueError('duplicate take id')
        ids.add(ident)
        noise = number(take['noise'], 0, 1)
        clipped = integer(take['clipped'])
        duration = number(take['duration'], 0, 3600)
        if duration == 0:
            raise ValueError('duration must be positive')
        reasons = []
        if noise > cap:
            reasons.append('noise')
        if clipped > clipcap:
            reasons.append('clipped')
        groups.setdefault(cue, []).append((noise, clipped, index, ident, duration, reasons))
    result = []
    for cue, rows in groups.items():
        eligible = sorted(row for row in rows if not row[5])
        result.append({'cue': cue, 'selected': eligible[0][3] if eligible else None,
                       'ranked': [r[3] for r in eligible],
                       'rejected': [{'id': r[3], 'reasons': r[5]} for r in rows if r[5]],
                       'selected_duration': eligible[0][4] if eligible else None})
    return {'cues': result}


def selftest():
    def t(ident, noise=.1, clipped=0, cue='salaam'):
        return dict(id=ident, cue=cue, noise=noise, clipped=clipped, duration=2)
    r = run({'takes': [t('a', .2), t('b'), t('c', .01, 1)]})['cues'][0]
    assert r['selected'] == 'b' and r['ranked'] == ['b', 'a']
    assert r['rejected'] == [{'id': 'c', 'reasons': ['clipped']}]
    assert run({'takes': []}) == {'cues': []}
    assert run({'takes': [t('a'), t('b')]})['cues'][0]['selected'] == 'a'
    assert run({'takes': [t('x', 1)]})['cues'][0]['selected'] is None
    assert run({'takes': [t('x', cue='سلام')]})['cues'][0]['cue'] == 'سلام'
    bad = [{}, {'takes': [t('a'), t('a')]}, {'takes': [t('a', float('nan'))]},
           {'takes': [t('a', clipped=True)]}, {'takes': [t('a')], 'max_noise': True},
           {'takes': [{}]}, {'takes': [dict(t('a'), duration=0)]}, {'takes': [t('a')]*1025}]
    for item in bad:
        try:
            run(item)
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
