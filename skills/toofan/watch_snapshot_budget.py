"""WATCH: check per-root logical snapshot bytes against an explicit byte limit.
Usage: python3 skills/toofan/watch_snapshot_budget.py < envelope.json ; --test
Input: {byte_limit:100, state:{version:1,watches:{'/demo':{
 snapshot:{'/demo/a':[123,42]}}}}}. Metadata is [mtime_ns, size_bytes].
Normalized absolute POSIX paths only; every file must be within its root.
Sums supplied regular-file sizes independently per watch; no global sum (nested
roots/hardlinks may double count). Equal limit is allowed. Reports excess and
up to 10 largest files per root, stable path tie-breaks. Empty root is zero,
missing/malformed metadata is an error, never silently zero. No filesystem,
capacity/free-space claim, compression accounting, hooks or state mutation.
Snapshot may be stale; limits are caller policy. Offline stdlib, --test.
"""
import copy
import json
import sys


def _path(value):
    if not isinstance(value, str) or not value or len(value) > 4000 or not value.startswith('/'):
        raise ValueError('absolute POSIX path required')
    if any(ord(c) < 32 or ord(c) == 127 for c in value) or chr(92) in value:
        raise ValueError('path controls/backslashes rejected')
    if value != '/' and any(c in ('', '.', '..') for c in value[1:].split('/')):
        raise ValueError('normalized path required')
    return value


def analyze(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    limit, state = data.get('byte_limit'), data.get('state')
    if type(limit) is not int or not 0 <= limit <= 10**18:
        raise ValueError('byte_limit must be integer 0..10**18')
    if not isinstance(state, dict) or type(state.get('version')) is not int or state['version'] != 1:
        raise ValueError('WATCH version 1 state required')
    watches = state.get('watches')
    if not isinstance(watches, dict) or len(watches) > 200:
        raise ValueError('at most 200 watches required')
    roots, count = [], 0
    for root, item in watches.items():
        _path(root)
        snapshot = item.get('snapshot') if isinstance(item, dict) else None
        if not isinstance(snapshot, dict) or len(snapshot) > 10000:
            raise ValueError('snapshot of at most 10000 files required')
        count += len(snapshot)
        if count > 50000:
            raise ValueError('at most 50000 total file entries')
        sizes = []
        for path, meta in snapshot.items():
            _path(path)
            if root != '/' and path != root and not path.startswith(root + '/'):
                raise ValueError('snapshot path outside root')
            if not isinstance(meta, list) or len(meta) != 2 or any(type(v) is not int for v in meta):
                raise ValueError('metadata must be [integer mtime_ns, integer bytes]')
            if not 0 <= meta[1] <= 10**18:
                raise ValueError('size_bytes must be 0..10**18')
            sizes.append({'path':path, 'bytes':meta[1]})
        total = sum(row['bytes'] for row in sizes)
        roots.append({'root':root, 'files':len(sizes), 'logical_bytes':total,
                      'over_limit':total > limit, 'excess_bytes':max(0,total-limit),
                      'largest':sorted(sizes, key=lambda r:(-r['bytes'], r['path']))[:10]})
    return {'byte_limit':limit, 'roots':roots, 'over_limit_roots':sum(r['over_limit'] for r in roots)}


def selftest():
    data = {'byte_limit':5, 'state':{'version':1, 'watches':{
        '/a':{'snapshot':{'/a/x':[1,3],'/a/y':[-1,3]}},
        '/a/x':{'snapshot':{'/a/x':[1,3]}}, '/empty':{'snapshot':{}}}}}
    saved = copy.deepcopy(data)
    r = analyze(data)
    assert r['over_limit_roots'] == 1 and data == saved
    assert r['roots'][0]['logical_bytes'] == 6 and r['roots'][0]['excess_bytes'] == 1
    assert [x['path'] for x in r['roots'][0]['largest']] == ['/a/x','/a/y']
    assert r['roots'][1]['logical_bytes'] == 3 and r['roots'][2]['logical_bytes'] == 0
    data['byte_limit'] = 6
    assert analyze(data)['over_limit_roots'] == 0
    assert analyze({'byte_limit':0,'state':{'version':1,'watches':{}}})['roots'] == []
    for path, meta in (('/ab/x',[1,1]),('/a/../x',[1,1]),('/a/x',[1,-1]),
                       ('/a/x',[True,1]),('/a/x',[1,False]),('/a/x',[1]),('/a/x',None)):
        bad = {'byte_limit':1,'state':{'version':1,'watches':{'/a':{'snapshot':{path:meta}}}}}
        try:
            analyze(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid snapshot accepted')
    for bad in (None, {}, {'byte_limit':True,'state':data['state']},
                {'byte_limit':0,'state':{'version':True,'watches':{}}}):
        try:
            analyze(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid envelope accepted')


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
  
