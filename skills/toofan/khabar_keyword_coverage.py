"""KHABAR companion: audit an edition against an explicit keyword brief.
Usage: python3 skills/toofan/khabar_keyword_coverage.py < edition.json
Input: {keywords: [str], headlines: [{title: str}]} (KHABAR headlines unchanged).
Output: keyword-to-one-based-position matrix, uncovered terms, unmatched rows,
and missing/blank titles as unknown. Unicode NFKC + casefold substring matching;
not semantic relevance, topic balance, truth or proof of absence from the news.
No network/writes; stdlib only; --test runs offline; invalid envelopes exit 2.
At most 100 keywords, 10000 rows, 10000 characters/title; trusted-size JSON only.
"""
import argparse
import json
import sys
import unicodedata


def normalized(text):
    return unicodedata.normalize('NFKC', text).casefold().strip()


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    words, rows = data.get('keywords'), data.get('headlines')
    if not isinstance(words, list) or not 1 <= len(words) <= 100:
        raise ValueError('1..100 keywords required')
    keys = []
    for word in words:
        if not isinstance(word, str) or not word.strip() or len(word) > 200:
            raise ValueError('nonblank keyword of at most 200 characters required')
        key = normalized(word)
        if not key or key in keys:
            raise ValueError('keywords must be unique after normalization')
        keys.append(key)
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError('at most 10000 headlines required')
    hits = [[] for _ in words]
    unmatched, unknown = [], []
    for pos, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError('headline object required')
        title = row.get('title')
        if title is None or (isinstance(title, str) and not title.strip()):
            unknown.append(pos)
            continue
        if not isinstance(title, str) or len(title) > 10000:
            raise ValueError('title must be text of at most 10000 characters')
        text = normalized(title)
        matches = [i for i, key in enumerate(keys) if key in text]
        if not matches:
            unmatched.append(pos)
        for i in matches:
            hits[i].append(pos)
    return {'keywords': [{'keyword': word, 'positions': positions}
                         for word, positions in zip(words, hits)],
            'uncovered': [word for word, positions in zip(words, hits) if not positions],
            'unmatched_positions': unmatched, 'unknown_title_positions': unknown,
            'known_titles': len(rows) - len(unknown),
            'basis': 'normalized title substrings; supplied edition only'}


def selftest():
    data = {'keywords': ['water', 'wind', 'fire'], 'headlines': [
        {'title': 'Water and WIND'}, {'title': 'wind'}, {'title': 'Earth'}]}
    result = run(data)
    assert result['keywords'][1]['positions'] == [1, 2]
    assert result['uncovered'] == ['fire'] and result['unmatched_positions'] == [3]
    assert data['headlines'][0]['title'] == 'Water and WIND'
    result = run({'keywords': ['STRASSE', 'water'], 'headlines': [
        {'title': 'Straße'}, {'title': 'ＷＡＴＥＲ'}, {}, {'title': ' '}, {'title': None}]})
    assert [r['positions'] for r in result['keywords']] == [[1], [2]]
    assert result['unknown_title_positions'] == [3, 4, 5] and result['known_titles'] == 2
    assert run({'keywords': ['a'], 'headlines': []})['uncovered'] == ['a']
    assert run({'keywords': ['rain'], 'headlines': [{'title': 'train'}]})['keywords'][0]['positions'] == [1]
    for bad in ({}, [], {'keywords': [], 'headlines': []},
                {'keywords': ['A', 'ａ'], 'headlines': []},
                {'keywords': ['a'], 'headlines': [None]},
                {'keywords': ['a'], 'headlines': [{'title': 4}]},
                {'keywords': ['a'] * 101, 'headlines': []},
                {'keywords': ['a'], 'headlines': [{'title': 'x' * 10001}]}):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        print('PASS ' + __file__.rsplit('/', 1)[-1])
        return 0
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, TypeError, OverflowError) as exc:
        print('Invalid input: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
