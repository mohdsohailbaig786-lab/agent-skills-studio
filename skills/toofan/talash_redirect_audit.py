"""TALASH companion: inspect explicitly recorded retrieval redirect chains.
Usage: python3 skills/toofan/talash_redirect_audit.py < chains.json ; --test
Input: {chains: [{label: str, urls: [absolute HTTP(S) URL, ...]}]}.
One-based edges flag HTTPS-to-HTTP downgrade, hostname changes and exact-URL
revisits; query/fragment variants remain distinct. A single URL has zero edges.
Caller must supply observed complete chains; TALASH does not record these
implicitly. No network, redirect following, safety verdict or SSRF protection.
Stdlib only; no writes; at most 1000 chains of 100 URLs, 8000 characters/URL.
"""
import argparse
import json
import sys
from urllib.parse import urlsplit


def parsed(url):
    if not isinstance(url, str) or not url or len(url) > 8000:
        raise ValueError('URL string required')
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url):
        raise ValueError('URL whitespace/control not allowed')
    p = urlsplit(url)
    if p.scheme not in ('http', 'https') or not p.hostname or p.username is not None or p.password is not None:
        raise ValueError('absolute HTTP(S) URL without credentials required')
    unused = p.port
    return p


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get('chains'), list) or len(data['chains']) > 1000:
        raise ValueError('chains list of at most 1000 required')
    out = []
    for row in data['chains']:
        if not isinstance(row, dict) or not isinstance(row.get('label'), str) or not row['label'].strip():
            raise ValueError('nonblank chain label required')
        urls = row.get('urls')
        if not isinstance(urls, list) or not 1 <= len(urls) <= 100:
            raise ValueError('1..100 observed URLs required')
        parts = [parsed(url) for url in urls]
        seen, revisits, hosts, downgrades = {urls[0]: 1}, [], [], []
        for i in range(1, len(urls)):
            edge = i
            if parts[i - 1].hostname != parts[i].hostname:
                hosts.append(edge)
            if parts[i - 1].scheme == 'https' and parts[i].scheme == 'http':
                downgrades.append(edge)
            if urls[i] in seen:
                revisits.append({'position': i + 1, 'first_position': seen[urls[i]]})
            else:
                seen[urls[i]] = i + 1
        out.append({'label': row['label'], 'hops': len(urls) - 1,
                    'host_change_edges': hosts, 'downgrade_edges': downgrades,
                    'revisits': revisits})
    return {'chains': out}


def selftest():
    def sample(*urls):
        return {'chains': [{'label': 'demo', 'urls': list(urls)}]}
    r = run(sample('https://a.test/a', 'https://b.test/b', 'http://b.test/c', 'https://a.test/a'))['chains'][0]
    assert r['hops'] == 3 and r['host_change_edges'] == [1, 3]
    assert r['downgrade_edges'] == [2] and r['revisits'] == [{'position': 4, 'first_position': 1}]
    r = run(sample('https://A.test/a', 'https://a.test/b', 'https://a.test/b'))['chains'][0]
    assert not r['host_change_edges'] and r['revisits'][0]['position'] == 3
    assert run(sample('https://a.test'))['chains'][0]['hops'] == 0
    assert run({'chains': []}) == {'chains': []}
    for data in (None, {}, sample(), sample('/relative'), sample('ftp://a.test'),
                 sample('https://a.test:bad'), sample('https://a.test/has space'),
                 {'chains': [{'label': '', 'urls': ['https://a.test']}]}):
        try:
            run(data)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid chain accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS: ' + __file__.rsplit('/', 1)[-1])
        return 0
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, TypeError, OverflowError) as exc:
        print('Invalid input: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
