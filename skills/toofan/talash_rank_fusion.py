"""TALASH companion: reciprocal-rank fusion of saved provider results.
Usage: python3 skills/toofan/talash_rank_fusion.py < searches.json
Input: list of {provider: unique label, results: [{url: exact URL}]} objects.
A SearchClient.search() result can be wrapped with its caller's provider label.
Output: ranked URLs, score and provider/rank contributions. One vote per URL per
provider; duplicates still occupy their original rank. Equal scores use URL order.
No content fetching, semantic matching or fact checking. Exact URLs stay distinct.
Offline stdlib; --test selftest; malformed/failed provider results exit 2.
"""
import argparse
import json
import sys
from urllib.parse import urlsplit


def run(data):
    if not isinstance(data, list) or len(data) > 50:
        raise ValueError('expected at most 50 provider result objects')
    providers, merged = set(), {}
    for group in data:
        if not isinstance(group, dict):
            raise ValueError('provider object required')
        provider, rows = group.get('provider'), group.get('results')
        if not isinstance(provider, str) or not provider.strip() or provider in providers:
            raise ValueError('nonempty unique provider labels required')
        if group.get('ok', True) is not True:
            raise ValueError('failed provider result: resolve failure before fusion')
        if not isinstance(rows, list) or len(rows) > 10000:
            raise ValueError('expected at most 10000 results per provider')
        providers.add(provider)
        seen = set()
        for rank, row in enumerate(rows, 1):
            url = row.get('url') if isinstance(row, dict) else None
            if not isinstance(url, str) or not url or any(c.isspace() for c in url):
                raise ValueError('nonempty HTTP(S) URL required')
            parts = urlsplit(url)
            if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username is not None or parts.password is not None:
                raise ValueError('HTTP(S) URL without credentials required')
            parts.port
            if url in seen:
                continue
            seen.add(url)
            merged.setdefault(url, []).append({'provider': provider, 'rank': rank})
    output = []
    for url, contributions in merged.items():
        contributions.sort(key=lambda c: c['provider'])
        score = sum(1 / (60 + c['rank']) for c in contributions)
        output.append({'url': url, 'score': score, 'contributions': contributions})
    output.sort(key=lambda row: (-row['score'], row['url']))
    return {'method': 'RRF k=60; exact URLs', 'results': output}


def selftest():
    a, b = 'https://a.test/', 'https://b.test/'
    def group(name, urls):
        return {'provider': name, 'results': [{'url': u} for u in urls]}
    sample = [group('wiki', [a, b]), group('ddg', [b])]
    result = run(sample)['results']
    assert result[0]['url'] == b and abs(result[0]['score'] - (1 / 62 + 1 / 61)) < 1e-14
    assert result[0]['contributions'] == [{'provider': 'ddg', 'rank': 1}, {'provider': 'wiki', 'rank': 2}]
    assert run(sample) == run(list(reversed(sample)))
    result = run([group('p', [a, a, b])])['results']
    assert len(result[0]['contributions']) == 1 and result[1]['contributions'][0]['rank'] == 3
    assert run([])['results'] == []
    assert run([group('z', [b]), group('a', [a])])['results'][0]['url'] == a
    for bad in ({}, [group('p', [a]), group('p', [b])], [group('p', ['/relative'])], [{'provider': 'p', 'results': [], 'ok': False}]):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('PASS: talash_rank_fusion (fusion, provenance, duplicates, ties, errors)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
    except (ValueError, TypeError, KeyError, OverflowError) as exc:
        parser.exit(2, 'Invalid input: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
