"""KHABAR: find normalized headline collisions across distinct exact links.
Usage: python3 skills/toofan/khabar_title_collisions.py < saved.json ; --test
Input: successful KHABAR {headlines:[{title,link}]} (omitted ok accepted).
NFC, casefold and whitespace folding only; punctuation remains significant.
Reports groups only when at least two different nonblank link strings occur.
Missing/blank title or link rows are quarantined with one-based positions.
No URL validation/canonicalization, network, truth or syndication inference.
Does not remove headlines. Trusted-size saved data; links may be private.
"""
import copy
import json
import sys
import unicodedata


def analyze(data):
    if not isinstance(data, dict) or ('ok' in data and data['ok'] is not True):
        raise ValueError('successful KHABAR object required')
    rows = data.get('headlines')
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError('headlines list of at most 10000 required')
    groups, skipped = {}, []
    for pos, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError('headline object required')
        title, link = row.get('title'), row.get('link')
        if title is not None and not isinstance(title, str):
            raise ValueError('title must be string or null')
        if link is not None and not isinstance(link, str):
            raise ValueError('link must be string or null')
        if not title or not title.strip() or not link or not link.strip():
            skipped.append(pos)
            continue
        key = ' '.join(unicodedata.normalize('NFC', title).casefold().split())
        group = groups.setdefault(key, {'normalized_title': key, 'positions': [], 'links': []})
        group['positions'].append(pos)
        if link not in group['links']:
            group['links'].append(link)
    return {'collisions': [g for g in groups.values() if len(g['links']) > 1],
            'skipped_positions': skipped, 'total_rows': len(rows)}


def selftest():
    data = {'ok': True, 'headlines': [
        {'title': ' CAFÉ  News ', 'link': 'https://a.test'},
        {'title': 'cafe\u0301 news', 'link': 'https://b.test'},
        {'title': 'café news', 'link': 'https://a.test'},
        {'title': 'café news!', 'link': 'https://c.test'},
        {'title': '', 'link': 'x'}, {}]}
    before = copy.deepcopy(data)
    result = analyze(data)
    assert result['collisions'] == [{'normalized_title': 'café news',
        'positions': [1, 2, 3], 'links': ['https://a.test', 'https://b.test']}]
    assert result['skipped_positions'] == [5, 6] and data == before
    assert analyze({'headlines': []})['collisions'] == []
    assert analyze({'headlines': [{'title':'a','link':'x'}] * 2})['collisions'] == []
    for bad in ([], {'ok':False,'headlines':[]}, {'headlines':{}},
                {'headlines':[1]}, {'headlines':[{'title':True}]},
                {'headlines':[{'title':'x','link':3}]}, {'headlines':[{}]*10001}):
        try:
            analyze(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        print('PASS: ' + __file__.rsplit('/', 1)[-1])
        return
    try:
        raw = sys.stdin.read(2000001)
        if len(raw) > 2000000:
            raise ValueError('input exceeds 2000000 characters')
        print(json.dumps(analyze(json.loads(raw)), ensure_ascii=False, allow_nan=False))
    except (ValueError, TypeError, OverflowError) as exc:
        parser.exit(2, 'Invalid input: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
