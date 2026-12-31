"""KHABAR companion: measure article-host concentration, not source truth.
Usage: python3 skills/toofan/khabar_source_balance.py < saved-khabar.json
Input: KHABAR read/read_many object with headlines list (link fields).
Output: exact-host unique article counts, dominant share, unknown/duplicate counts.
Hostnames are not editorial owners; subdomains stay separate. Unknown links do
not enter the share denominator. No retrieval, URL rewriting, or credibility score.
Offline stdlib; --test runs deterministic selftest. Invalid shape exits 2.
"""
import argparse
import json
import sys
from urllib.parse import urlsplit


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get('headlines'), list):
        raise ValueError('expected KHABAR object with headlines list')
    if len(data['headlines']) > 10000:
        raise ValueError('at most 10000 headlines')
    hosts, seen = {}, set()
    unknown = duplicates = 0
    for row in data['headlines']:
        if not isinstance(row, dict):
            raise ValueError('headline must be an object')
        link = row.get('link')
        try:
            if not isinstance(link, str) or any(c.isspace() for c in link):
                raise ValueError('bad link')
            parts = urlsplit(link)
            if parts.scheme.lower() not in ('http', 'https') or not parts.hostname or parts.username is not None or parts.password is not None:
                raise ValueError('bad article URL')
            parts.port
            host = parts.hostname.lower()
        except ValueError:
            unknown += 1
            continue
        if link in seen:
            duplicates += 1
            continue
        seen.add(link)
        hosts[host] = hosts.get(host, 0) + 1
    total = len(seen)
    counts = sorted(hosts.items(), key=lambda pair: (-pair[1], pair[0]))
    return {'unique_articles': total, 'unknown_links': unknown,
            'duplicate_links': duplicates,
            'hosts': [{'host': h, 'articles': n} for h, n in counts],
            'dominant_share': counts[0][1] / total if total else None,
            'basis': 'exact article hostname; not editorial independence'}


def selftest():
    def payload(*links):
        return {'headlines': [{'link': x} for x in links]}
    result = run(payload('https://a.test/1', 'https://a.test/2', 'https://b.test/1'))
    assert result['unique_articles'] == 3 and result['dominant_share'] == 2 / 3
    assert result['hosts'][0] == {'host': 'a.test', 'articles': 2}
    result = run(payload('https://a.test/1', 'https://a.test/1', None, '/relative', 'https://u:p@a.test/'))
    assert (result['duplicate_links'], result['unknown_links'], result['unique_articles']) == (1, 3, 1)
    assert run(payload())['dominant_share'] is None
    assert run(payload('https://[broken'))['unknown_links'] == 1
    assert run(payload('https://B.test/1', 'https://a.test/1'))['hosts'][0]['host'] == 'a.test'
    for bad in ([], {}, {'headlines': [None]}):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid shape accepted')
    print('PASS: khabar_source_balance (normal, duplicates, unknown, empty, validation)')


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
