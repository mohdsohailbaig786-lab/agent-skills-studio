"""VOICE companion: audit explicit narration lexicon coverage; never synthesize.
Input JSON: {"text":"Salaam dost salaam", "lexicon":{"salaam":"sa-laam"}}.
API run(data) returns covered occurrences, uncovered types/counts, unused keys.
Whitespace tokens, optional casefold (default true), punctuation stays literal.
Keys must be single tokens; casefold collisions rejected. No phonetic accuracy
claim, auto guesses, downloads, files written or external packages.
Bounds: text <=40000 chars/4096 tokens, <=1024 entries, values <=256 chars.
Run: python3 skills/bijli/voice_lexicon_audit.py input.json | --test
Invalid/missing/oversized input or I/O errors: stderr and exit 2.
"""
import json
from collections import Counter


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    text, lexicon = data.get('text'), data.get('lexicon')
    fold = data.get('casefold', True)
    if not isinstance(text, str) or len(text) > 40000 or type(fold) is not bool:
        raise ValueError('bounded text and boolean casefold required')
    if not isinstance(lexicon, dict) or len(lexicon) > 1024:
        raise ValueError('lexicon object <=1024 entries required')
    norm = str.casefold if fold else str.__str__
    entries = {}
    for key, value in lexicon.items():
        if (not isinstance(key, str) or not key or len(key) > 256
                or len(key.split()) != 1 or key.strip() != key
                or not isinstance(value, str) or not value.strip() or len(value) > 256):
            raise ValueError('single-token keys and nonblank bounded pronunciations required')
        key = norm(key)
        if key in entries:
            raise ValueError('normalized lexicon collision')
        entries[key] = value
    tokens = [norm(word) for word in text.split()]
    if len(tokens) > 4096:
        raise ValueError('too many tokens')
    counts = Counter(tokens)
    covered = sum(count for word, count in counts.items() if word in entries)
    return {'tokens': len(tokens), 'covered': covered,
            'coverage': covered / len(tokens) if tokens else None,
            'uncovered': [{'token': word, 'count': counts[word]}
                          for word in sorted(counts) if word not in entries],
            'unused': sorted(set(entries) - set(tokens))}


def selftest():
    data = {'text': 'Salaam dost salaam', 'lexicon': {'salaam': 'sa-laam', 'x': 'eks'}}
    out = run(data)
    assert out['covered'] == 2 and out['coverage'] == 2/3
    assert out['uncovered'] == [{'token': 'dost', 'count': 1}] and out['unused'] == ['x']
    assert data['text'] == 'Salaam dost salaam'
    assert run({'text': '', 'lexicon': {}})['coverage'] is None
    assert run({'text': 'سلام سلام!', 'lexicon': {'سلام': 'salaam'}})['covered'] == 1
    assert run({'text': 'A a', 'lexicon': {'a': 'ay'}, 'casefold': False})['covered'] == 1
    for bad in [{}, [], {'text': 'a', 'lexicon': {'A': 'a', 'a': 'b'}},
                {'text': 'x', 'lexicon': {'two words': 'x'}},
                {'text': 'a', 'lexicon': {}, 'casefold': 1},
                {'text': 'a '*4097, 'lexicon': {}},
                {'text': 'a', 'lexicon': {'a': ''}}]:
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
