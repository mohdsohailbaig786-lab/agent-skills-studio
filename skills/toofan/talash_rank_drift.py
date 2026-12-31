"""TALASH companion: compare top-k rankings for one query/provider.
Usage: python3 skills/toofan/talash_rank_drift.py < comparison.json ; --test
Input: {before: {query, provider, results:[{url}]}, after: same, k:1..1000}.
Explicitly failed searches and mismatched query/provider are rejected. Exact URLs
are identities. Duplicate URLs reject the snapshot (never silently shift ranks).
Output: entrants/exits in rank order, shared rank movement (positive = climbed),
and top-k Jaccard overlap (null for both empty). Not cross-provider rank fusion,
relevance/quality scoring, fetching, URL canonicalization or proof of web changes.
Stdlib offline; trusted-size saved results only. Invalid input exits 2.
"""
import argparse
import json
import sys
from urllib.parse import urlsplit


def snapshot(data, k):
    if not isinstance(data, dict) or data.get('ok', True) is not True:
        raise ValueError('successful search object required')
    for key in ('query', 'provider'):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError('explicit query/provider required')
    rows = data.get('results')
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError('at most 10000 results required')
    urls, seen = [], set()
    for row in rows:
        url = row.get('url') if isinstance(row, dict) else None
        if not isinstance(url, str) or not url or any(c.isspace() for c in url):
            raise ValueError('HTTP(S) URL required')
        parts = urlsplit(url)
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username is not None or parts.password is not None:
            raise ValueError('HTTP(S) URL without credentials required')
        parts.port
        if url in seen:
            raise ValueError('duplicate URL in snapshot')
        seen.add(url)
        urls.append(url)
    return {url: rank for rank, url in enumerate(urls[:k], 1)}


def run(data):
    if not isinstance(data, dict):
        raise ValueError('comparison object required')
    k = data.get('k', 10)
    if type(k) is not int or not 1 <= k <= 1000:
        raise ValueError('k must be integer 1..1000')
    before, after = data.get('before'), data.get('after')
    old, new = snapshot(before, k), snapshot(after, k)
    if any(before[key] != after[key] for key in ('query', 'provider')):
        raise ValueError('query and provider must match exactly')
    union = old.keys() | new.keys()
    return {'k': k, 'before_count': len(old), 'after_count': len(new),
            'entrants': [u for u in new if u not in old],
            'exits': [u for u in old if u not in new],
            'shared': [{'url': u, 'before_rank': old[u], 'after_rank': new[u],
                        'climbed': old[u] - new[u]} for u in new if u in old],
            'jaccard': len(old.keys() & new.keys()) / len(union) if union else None}


def selftest():
    def group(*names):
        return {'query': 'water', 'provider': 'wikipedia',
                'results': [{'url': 'https://example.test/' + n} for n in names]}
    def pair(a, b, k=2):
        return {'before': a, 'after': b, 'k': k}
    r = run(pair(group('a', 'b', 'c'), group('b', 'c', 'a')))
    assert r['entrants'] == ['https://example.test/c']
    assert r['exits'] == ['https://example.test/a']
    assert r['shared'][0]['climbed'] == 1 and r['jaccard'] == 1 / 3
    assert run(pair(group(), group()))['jaccard'] is None
    assert run(pair(group('a'), group('a')))['jaccard'] == 1
    assert run(pair(group(), group('a')))['jaccard'] == 0
    bads = [pair(group('a', 'a'), group()), pair(group(), group(), True),
            pair(group(), dict(group(), query='other')),
            pair(group(), dict(group(), ok=False)),
            pair(group(), dict(group(), results=[{'url': '/relative'}])), {}]
    for bad in bads:
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid comparison accepted')
    print('PASS: talash_rank_drift (top-k, movement, overlap, empty, identity, validation)')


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
    
