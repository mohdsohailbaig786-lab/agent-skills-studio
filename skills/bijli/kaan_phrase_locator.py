"""KAAN companion: find exact phrases in supplied timestamped word records.
Input: {"words":[{"text":"hello","start":0,"end":0.4}],"phrase":"hello"}.
run(data) returns every match as half-open word indices plus start/end seconds.
Whitespace phrase tokens; word records must each contain one unpadded token.
Casefold defaults true; punctuation literal. Adjacent words may be separated
by at most max_gap seconds (default 1). Matches can overlap by word index.
Words must be chronological and nonoverlapping; no ASR, audio alignment,
fuzzy search, confidence generation or editing. Empty words gives no matches.
Bounds: <=4096 words, <=64 phrase tokens/4096 chars, words <=256 chars,
finite times [0,86400], end>start, max_gap [0,3600]. Offline stdlib/no writes.
Usage: python3 skills/bijli/kaan_phrase_locator.py input.json | --test
JSON <=1000000 chars. Missing/invalid input and I/O errors exit 2 on stderr.
"""
import json
import math


def number(value, low, high):
    return type(value) in (int, float) and math.isfinite(value) and low <= value <= high


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    words, phrase = data.get('words'), data.get('phrase')
    fold, gap = data.get('casefold', True), data.get('max_gap', 1)
    if not isinstance(words, list) or len(words) > 4096:
        raise ValueError('words list <=4096 required')
    if not isinstance(phrase, str) or len(phrase) > 4096 or not 1 <= len(phrase.split()) <= 64:
        raise ValueError('nonblank phrase <=64 tokens required')
    if type(fold) is not bool or not number(gap, 0, 3600):
        raise ValueError('boolean casefold and bounded max_gap required')
    norm = str.casefold if fold else str.__str__
    tokens, previous = [], 0
    for word in words:
        if not isinstance(word, dict):
            raise ValueError('word object required')
        text, start, end = word.get('text'), word.get('start'), word.get('end')
        if (not isinstance(text, str) or not 1 <= len(text) <= 256
                or len(text.split()) != 1 or text.strip() != text):
            raise ValueError('one unpadded token per word required')
        if not number(start, 0, 86400) or not number(end, 0, 86400) or end <= start or start < previous:
            raise ValueError('positive chronological nonoverlapping word intervals required')
        tokens.append(norm(text))
        previous = end
    target = [norm(token) for token in phrase.split()]
    size, matches = len(target), []
    for i in range(len(words) - size + 1):
        if tokens[i:i+size] != target:
            continue
        if any(words[j]['start'] - words[j-1]['end'] > gap for j in range(i+1, i+size)):
            continue
        matches.append({'first': i, 'stop': i+size,
                        'start': words[i]['start'], 'end': words[i+size-1]['end']})
    return {'matches': matches, 'count': len(matches)}


def selftest():
    words = [{'text': 'A', 'start': 0, 'end': 1},
             {'text': 'a', 'start': 1, 'end': 2}, {'text': 'a', 'start': 3, 'end': 4}]
    out = run({'words': words, 'phrase': 'a a'})
    assert out['matches'] == [{'first': 0, 'stop': 2, 'start': 0, 'end': 2},
                              {'first': 1, 'stop': 3, 'start': 1, 'end': 4}]
    assert run({'words': words, 'phrase': 'a a', 'max_gap': 0})['count'] == 1
    assert run({'words': words, 'phrase': 'a a', 'casefold': False})['count'] == 1
    assert words[0]['text'] == 'A'
    assert run({'words': [], 'phrase': 'سلام'})['count'] == 0
    assert run({'words': [{'text': 'سلام', 'start': 0, 'end': .5}], 'phrase': 'سلام'})['count'] == 1
    for bad in [{}, [], {'words': [], 'phrase': ''},
                {'words': [{}], 'phrase': 'a'}, {'words': words, 'phrase': 'a', 'max_gap': True},
                {'words': [dict(text='a', start=0, end=float('nan'))], 'phrase': 'a'},
                {'words': [dict(text='a b', start=0, end=1)], 'phrase': 'a'},
                {'words': words[::-1], 'phrase': 'a'},
                {'words': words, 'phrase': 'a', 'casefold': 1}]:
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
  
