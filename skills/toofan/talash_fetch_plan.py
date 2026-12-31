"""TALASH: plan host-fair page retrieval before spending a request budget.
Usage: python3 skills/toofan/talash_fetch_plan.py < plan.json ; --test
Input: {limit:3, per_host:2, results:[{url:HTTP(S)}, ...]}.
Exact URL dedupe, then round-robin by lowercased hostname's first appearance;
within each host input rank is preserved. Different ports/schemes share a host
cap; subdomains remain distinct. Duplicate rows retain positions and reasons.
Output selected rows in execution order and omitted positions in input order.
Not rank fusion or excerpt packing; no requests, DNS, redirects, safety verdict,
source quality claim or guarantee of independent editorial ownership. Planned
pages can fail later. Stdlib/offline, no writes; invalid input exits 2.
"""
import copy
import json
import sys
from collections import deque
from urllib.parse import urlsplit


def analyze(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    limit, cap, rows = data.get('limit'), data.get('per_host'), data.get('results')
    for value in (limit, cap):
        if type(value) is not int or not 0 <= value <= 1000:
            raise ValueError('limit and per_host must be integers 0..1000')
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError('at most 10000 results required')
    hosts, seen, omitted = {}, set(), {}
    for pos, row in enumerate(rows, 1):
        url = row.get('url') if isinstance(row, dict) else None
        if not isinstance(url, str) or not url or len(url) > 8000:
            raise ValueError('result URL required')
        if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url):
            raise ValueError('URL whitespace/control rejected')
        u = urlsplit(url)
        port = u.port
        if u.scheme not in ('http', 'https') or not u.hostname or u.username is not None or u.password is not None:
            raise ValueError('HTTP(S) URL without credentials required')
        if url in seen:
            omitted[pos] = 'duplicate_url'
            continue
        seen.add(url)
        hosts.setdefault(u.hostname.lower(), []).append({'position':pos, 'url':url})
    queue = deque()
    for host, candidates in hosts.items():
        for row in candidates[cap:]:
            omitted[row['position']] = 'per_host_cap'
        if candidates[:cap]:
            queue.append(deque(candidates[:cap]))
    selected = []
    while queue:
        bucket = queue.popleft()
        row = bucket.popleft()
        if len(selected) < limit:
            selected.append(row)
        else:
            omitted[row['position']] = 'total_limit'
        if bucket:
            queue.append(bucket)
    return {'selected':selected,
            'omitted':[{'position':p, 'reason':omitted[p]} for p in sorted(omitted)],
            'planned_requests':len(selected), 'unused_budget':max(0,limit-len(selected))}


def selftest():
    urls = ['https://A.test/a','http://a.test:80/b','https://b.test/a',
            'https://A.test/a','https://c.test/a','https://a.test/c']
    data = {'limit':4, 'per_host':2, 'results':[{'url':u} for u in urls]}
    saved = copy.deepcopy(data)
    r = analyze(data)
    assert [x['position'] for x in r['selected']] == [1,3,5,2]
    assert r['omitted'] == [{'position':4,'reason':'duplicate_url'}, {'position':6,'reason':'per_host_cap'}]
    assert r['unused_budget'] == 0 and data == saved
    data['limit'] = 1
    r = analyze(data)
    assert r['planned_requests'] == 1 and len(r['omitted']) == 5
    assert r['omitted'][0] == {'position':2,'reason':'total_limit'}
    data['per_host'] = 0
    assert not analyze(data)['selected']
    assert analyze({'limit':3,'per_host':2,'results':[]})['unused_budget'] == 3
    for value in (None, {}, {'limit':True,'per_host':1,'results':[]},
                  {'limit':1,'per_host':-1,'results':[]}):
        try:
            analyze(value)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid policy accepted')
    for url in ('', 'file:///tmp/x', 'https://a.test:bad', 'https://u:p@a.test', 'https://a.test/ x', None):
        try:
            analyze({'limit':1,'per_host':1,'results':[{'url':url}]})
        except ValueError:
            pass
        else:
            raise AssertionError('invalid URL accepted')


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
  
