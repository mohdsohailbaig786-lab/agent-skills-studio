"""VOICE companion: plan index-aligned narration pickups, not speech generation.
Usage: python3 skills/bijli/voice_pickup_plan.py input.json | --test
Input: {"before":["hello","world"],"after":["hello","duniya"],"context":1}.
Output: changed zero-based indices and merged half-open recording ranges,
including new script lines and changed indices for each range. Adjacent ranges
merge. Exact text comparison: whitespace/case changes require a pickup too.
Equal-length lists only, <=512 strings each and <=40000 combined characters;
context is an integer 0..32, default 0. No insert/delete alignment or WAV edits.
Invalid/missing inputs, oversized JSON and I/O errors: stderr and exit 2.
Offline Python stdlib; no network, dependencies, output writes or import I/O.
"""
import json
from pathlib import Path
import sys


def analyze(data):
    if not isinstance(data, dict):
        raise ValueError('expected object')
    before, after = data.get('before'), data.get('after')
    for lines in (before, after):
        if not isinstance(lines, list) or len(lines) > 512:
            raise ValueError('scripts must be lists of at most 512 strings')
        if any(not isinstance(line, str) for line in lines):
            raise ValueError('script lines must be strings')
    if len(before) != len(after):
        raise ValueError('scripts must be index-aligned and equal length')
    if sum(map(len, before)) + sum(map(len, after)) > 40000:
        raise ValueError('combined character budget exceeded')
    context = data.get('context', 0)
    if type(context) is not int or not 0 <= context <= 32:
        raise ValueError('context must be integer 0..32')
    changed = [i for i, (old, new) in enumerate(zip(before, after)) if old != new]
    spans = []
    for index in changed:
        start, end = max(0, index - context), min(len(after), index + context + 1)
        if spans and start <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], end)
        else:
            spans.append([start, end])
    ranges = [{'start': a, 'end': b, 'lines': after[a:b],
               'changed': [i for i in changed if a <= i < b]} for a, b in spans]
    return {'changed': changed, 'ranges': ranges,
            'record_lines': sum(b - a for a, b in spans)}


def selftest():
    r = analyze({'before': ['a', 'b', 'c', 'd', 'e'],
                 'after': ['a', 'B', 'c', 'D', 'e'], 'context': 1})
    assert r == {'changed': [1, 3], 'ranges': [{'start': 0, 'end': 5,
                  'lines': ['a', 'B', 'c', 'D', 'e'], 'changed': [1, 3]}], 'record_lines': 5}
    r = analyze({'before': ['a', 'b', 'c'], 'after': ['A', 'b', 'C']})
    assert [(s['start'], s['end']) for s in r['ranges']] == [(0, 1), (2, 3)]
    assert analyze({'before': [], 'after': []})['ranges'] == []
    assert analyze({'before': ['سلام', ''], 'after': ['سلام ', 'नमस्ते']})['changed'] == [0, 1]
    assert analyze({'before': ['x'] * 512, 'after': ['x'] * 512})['record_lines'] == 0
    source = {'before': ['a'], 'after': ['b'], 'context': 32}
    assert analyze(source)['ranges'][0]['end'] == 1 and source['before'] == ['a']
    bad = [None, {}, {'before': [], 'after': ['a']}, {'before': [1], 'after': ['a']},
           {'before': 'x', 'after': []}, {'before': [], 'after': None},
           {'before': ['a'] * 513, 'after': ['a'] * 513},
           {'before': ['x' * 40001], 'after': ['']}]
    bad += [dict(before=[], after=[], context=c) for c in [True, -1, 33, 1.0, None]]
    for item in bad:
        try:
            analyze(item)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('voice_pickup_plan: PASS (normal, Unicode/empty/bounds, invalid)')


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
