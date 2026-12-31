"""KAAN companion: revisable stable-prefix events from ASR partial hypotheses.
Usage: python3 skills/bijli/kaan_partial_stability.py input.json | --test
Input: {"partials":["hello","hello world"],"window":2}.
Output: each observation's stable/pending token arrays, retract count and append
array. Remove retract tokens from the PREVIOUS stable display, then append.
Stable = exact whitespace-token common prefix of the last window observations;
empty until a full window arrives. It MAY retract and is NOT final recognition.
Bounds: window integer 2..32, <=256 partial strings, <=20000 total characters,
<=512 tokens per partial. No punctuation/case normalization or model inference.
Invalid/missing/boolean data or I/O errors: stderr, exit 2. JSON <=1000000 chars.
Offline stdlib only; no audio, network, file writes or import-time I/O.
"""
import json
from pathlib import Path
import sys


def _prefix(a, b):
    size = 0
    for x, y in zip(a, b):
        if x != y:
            break
        size += 1
    return a[:size]


def stabilize(data):
    if not isinstance(data, dict):
        raise ValueError('expected an object')
    partials = data.get('partials')
    window = data.get('window', 2)
    if type(window) is not int or not 2 <= window <= 32:
        raise ValueError('window must be an integer 2..32')
    if not isinstance(partials, list) or len(partials) > 256:
        raise ValueError('partials must be a list of at most 256 strings')
    history, events, previous, total = [], [], [], 0
    for index, text in enumerate(partials):
        if not isinstance(text, str):
            raise ValueError('each partial must be a string')
        total += len(text)
        if total > 20000:
            raise ValueError('text budget exceeded')
        tokens = text.split()
        if len(tokens) > 512:
            raise ValueError('partial exceeds 512 tokens')
        history.append(tokens)
        history = history[-window:]
        stable = history[0][:] if len(history) == window else []
        for prior in history[1:]:
            stable = _prefix(stable, prior)
        common = len(_prefix(previous, stable))
        events.append({'index': index, 'stable': stable, 'pending': tokens[len(stable):],
                       'retract': len(previous) - common, 'append': stable[common:]})
        previous = stable
    return {'window': window, 'events': events, 'final': False}


def selftest():
    result = stabilize({'partials': ['hello', 'hello world', 'hello there', 'good day', 'good day']})
    events = result['events']
    assert [e['stable'] for e in events] == [[], ['hello'], ['hello'], [], ['good', 'day']]
    assert events[3]['retract'] == 1 and events[4]['append'] == ['good', 'day']
    assert events[2]['pending'] == ['there'] and result['final'] is False
    messy = stabilize({'partials': [' السلام  علیکم', 'السلام علیکم', '', 'नमस्ते', 'नमस्ते']})
    assert messy['events'][1]['stable'] == ['السلام', 'علیکم']
    assert messy['events'][2]['retract'] == 2
    assert messy['events'][-1]['stable'] == ['नमस्ते']
    assert stabilize({'partials': []})['events'] == []
    assert stabilize({'partials': ['A', 'a']})['events'][-1]['stable'] == []
    assert stabilize({'partials': ['x', 'x'], 'window': 3})['events'][-1]['stable'] == []
    triple = stabilize({'partials': ['a b', 'a b c', 'a b d', 'a'], 'window': 3})
    assert triple['events'][2]['stable'] == ['a', 'b']
    assert triple['events'][3]['retract'] == 1
    for sample in [result, messy, triple]:
        display = []
        for event in sample['events']:
            keep = len(display) - event['retract']
            assert keep >= 0
            display = display[:keep] + event['append']
            assert display == event['stable']
    invalid = [None, {}, {'partials': 'x'}, {'partials': [None]},
               {'partials': ['x' * 20001]}, {'partials': ['x ' * 513]},
               {'partials': [''] * 257}]
    invalid += [{'partials': [], 'window': v} for v in [1, 33, None, True, 2.0, '2']]
    for data in invalid:
        try:
            stabilize(data)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('kaan_partial_stability: PASS (normal, revisions/Unicode, adhura/invalid)')


def main():
    if sys.argv[1:] == ['--test']:
        selftest()
        return
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: kaan_partial_stability.py input.json | --test')
        with Path(sys.argv[1]).open(encoding='utf-8') as source:
            raw = source.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('JSON too large')
        print(json.dumps(stabilize(json.loads(raw)), ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, RecursionError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
