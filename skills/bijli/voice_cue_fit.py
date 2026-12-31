"""VOICE companion: audit narration cue budgets (estimates, not synthesis).
Usage: python3 skills/bijli/voice_cue_fit.py input.json | --test
Input: {"cues":[{"start":0,"end":2,"text":"salaam duniya"}],"wpm":150}.
Output: per-cue whitespace word counts, estimated seconds, slack, required WPM
and fit at the supplied constant speaking rate; punctuation adds no pause.
Bounds: <=512 non-overlapping ordered cues, <=20000 total text characters,
0..86400 second endpoints, 30..600 WPM. Empty cue lists/text are allowed.
Invalid/missing/boolean/nonfinite data or I/O errors: stderr, exit 2.
Offline stdlib only; no audio, model, network, file writes or import-time I/O.
Word counts are whitespace heuristics, not language-aware duration predictions.
"""
import json
import math
from pathlib import Path
import sys


def _number(value, name, low, high):
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not low <= value <= high or not math.isfinite(value)):
        raise ValueError(name + ' out of range')
    return value


def audit(data):
    if not isinstance(data, dict):
        raise ValueError('expected an object')
    cues = data.get('cues')
    if not isinstance(cues, list) or len(cues) > 512:
        raise ValueError('cues must be a list of at most 512')
    wpm = _number(data.get('wpm', 150), 'wpm', 30, 600)
    rows, previous, total = [], 0, 0
    for index, cue in enumerate(cues):
        if not isinstance(cue, dict) or not isinstance(cue.get('text'), str):
            raise ValueError('cue needs text')
        text = cue['text']
        total += len(text)
        if total > 20000:
            raise ValueError('text budget exceeded')
        start = _number(cue.get('start'), 'start', 0, 86400)
        end = _number(cue.get('end'), 'end', 0, 86400)
        if end <= start or start < previous:
            raise ValueError('cues must be ordered, positive and non-overlapping')
        previous = end
        words = len(text.split())
        available = end - start
        estimated = words * 60 / wpm
        rows.append({'index': index, 'words': words, 'available_seconds': available,
                     'estimated_seconds': estimated, 'slack_seconds': available - estimated,
                     'required_wpm': words * 60 / available,
                     'fits': estimated <= available})
    return {'wpm': wpm, 'cues': rows, 'over_budget': sum(not r['fits'] for r in rows),
            'method': 'whitespace words at constant WPM; no pause allowance'}


def selftest():
    def cue(start, end, text):
        return {'start': start, 'end': end, 'text': text}
    rows = audit({'wpm': 120, 'cues': [cue(0, 1, 'hello world'),
                  cue(1, 1.5, 'three more words')]})
    assert rows['cues'][0]['fits'] and rows['cues'][0]['slack_seconds'] == 0
    assert rows['cues'][1]['required_wpm'] == 360 and rows['over_budget'] == 1
    messy = audit({'cues': [cue(0, 2, '  السلام   علیکم\nनमस्ते  '), cue(2, 3, '  ')]})
    assert [r['words'] for r in messy['cues']] == [3, 0]
    assert messy['cues'][1]['required_wpm'] == 0
    assert audit({'cues': []})['over_budget'] == 0
    assert audit({'cues': [cue(86399, 86400, 'a')], 'wpm': 600})['cues'][0]['fits']
    invalid = [None, {}, {'cues': {}}, {'cues': [cue(0, 0, 'x')]},
               {'cues': [cue(1, 2, 'x'), cue(1.5, 3, 'y')]},
               {'cues': [cue(True, 2, 'x')]}, {'cues': [cue(0, 2, 7)]},
               {'cues': [cue(0, float('inf'), 'x')]},
               {'cues': [cue(0, 2, 'x' * 20001)]}, {'cues': [{}]},
               {'cues': [cue(0, 1, '')] * 513}]
    invalid += [{'cues': [], 'wpm': v} for v in [None, True, 0, 601, float('nan'), '150']]
    for data in invalid:
        try:
            audit(data)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('voice_cue_fit: PASS (normal, messy/Unicode, adhura/invalid)')


def main():
    if sys.argv[1:] == ['--test']:
        selftest()
        return
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: voice_cue_fit.py input.json | --test')
        with Path(sys.argv[1]).open(encoding='utf-8') as source:
            raw = source.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('JSON too large')
        print(json.dumps(audit(json.loads(raw)), ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, RecursionError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
