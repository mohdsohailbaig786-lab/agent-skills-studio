"""KHABAR: evaluate an explicit live-feed quorum from saved read_many metadata.
Usage: python3 skills/toofan/khabar_feed_quorum.py < envelope.json ; --test
Input: {required_live: 1, feeds: [{url, ok, source, warning?}]}.
One vote per exact URL; duplicate URL observations are rejected as ambiguous.
Only ok=true AND source=network counts as live. Cache success is degraded,
not failure. Missing/unknown source stays unknown. ok=false always failed.
Warning positions remain visible even for live successes. Empty feeds are valid
and cannot meet a positive quorum. No fetching, freshness/truth/completeness
claim, URL canonicalization, cache mutation or relaxation of read_many.ok.
Stdlib/offline, side-effect-free import; invalid input exits 2.
"""
import copy
import json
import sys
from urllib.parse import urlsplit


def analyze(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    need, feeds = data.get('required_live'), data.get('feeds')
    if type(need) is not int or not 1 <= need <= 1000:
        raise ValueError('required_live must be integer 1..1000')
    if not isinstance(feeds, list) or len(feeds) > 1000:
        raise ValueError('feeds list of at most 1000 required')
    groups = {key: [] for key in ('live', 'cache', 'failed', 'unknown', 'warnings')}
    seen = set()
    for pos, feed in enumerate(feeds, 1):
        if not isinstance(feed, dict) or type(feed.get('ok')) is not bool:
            raise ValueError('each feed needs explicit boolean ok')
        url = feed.get('url')
        if not isinstance(url, str) or not url or len(url) > 8000:
            raise ValueError('feed URL required')
        if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url):
            raise ValueError('URL whitespace/control rejected')
        u = urlsplit(url)
        port = u.port
        if u.scheme not in ('http', 'https') or not u.hostname or u.username is not None or u.password is not None:
            raise ValueError('HTTP(S) URL without credentials required')
        if url in seen:
            raise ValueError('duplicate feed URL is ambiguous')
        seen.add(url)
        source, warning = feed.get('source'), feed.get('warning')
        if source is not None and not isinstance(source, str):
            raise ValueError('source must be string or null')
        if warning is not None and not isinstance(warning, str):
            raise ValueError('warning must be string or null')
        kind = 'failed' if not feed['ok'] else {'network':'live', 'cache':'cache'}.get(source, 'unknown')
        groups[kind].append(pos)
        if warning:
            groups['warnings'].append(pos)
    count = len(groups['live'])
    return dict(groups, required_live=need, live_count=count,
                shortfall=max(0, need-count), quorum_met=count >= need)


def selftest():
    data = {'required_live':2, 'feeds':[
        {'url':'https://a.test/', 'ok':True, 'source':'network', 'warning':'cache write failed'},
        {'url':'https://b.test/', 'ok':True, 'source':'cache'},
        {'url':'https://c.test/', 'ok':False, 'source':'network'},
        {'url':'https://d.test/', 'ok':True}]}
    saved = copy.deepcopy(data)
    r = analyze(data)
    assert r['live'] == [1] and r['cache'] == [2] and r['failed'] == [3]
    assert r['unknown'] == [4] and r['warnings'] == [1]
    assert not r['quorum_met'] and r['shortfall'] == 1 and data == saved
    data['required_live'] = 1
    assert analyze(data)['quorum_met']
    assert analyze({'required_live':1, 'feeds':[]})['shortfall'] == 1
    bad = [None, {}, {'required_live':True,'feeds':[]},
           {'required_live':0,'feeds':[]}, {'required_live':1,'feeds':[{}]}]
    for change in ({'url':'https://u:p@a.test'}, {'url':'https://a.test:bad'},
                   {'url':'https://a.test/ x'}, {'ok':1}, {'source':5}, {'warning':False}):
        row = dict(data['feeds'][0], **change)
        bad.append({'required_live':1, 'feeds':[row]})
    bad.append({'required_live':1, 'feeds':[data['feeds'][0]]*2})
    for value in bad:
        try:
            analyze(value)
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
    except (ValueError, TypeError) as exc:
        parser.exit(2, 'Invalid input: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
