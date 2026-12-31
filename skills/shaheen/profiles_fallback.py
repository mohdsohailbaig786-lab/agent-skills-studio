"""PROFILES companion: ordered settings fallback with provenance, no storage.

resolve_setting(profiles, path): profiles is highest-priority-first list of
unique named v1 exports; path is a nonempty list of literal dictionary keys.
Missing keys fall through. Explicit null/false/zero/empty values STOP fallback.
A non-object ancestor BLOCKS lookup; never silently resurrect a lower value.
Returns status/source/path/trace and value only on resolution (detached copy).
Trace reveals names/key path but no unselected values; selected values MAY be
private. No memory, tags or extensions are returned. No writes or active user
changes. This is per-key fallback, NOT deep merge, reconciliation or auth.
Only finite acyclic JSON is accepted, depth <=32, <=64 profiles, <=32 keys.
CLI stdin: {"profiles": [exports...], "path": ["ui", "language"]}.
Exit 0 resolved, 1 missing/blocked, 2 invalid input; --test is offline/stdlib.
"""
import argparse
import copy
import json
import math
import sys


def _json(value, depth=0, active=None):
    if depth > 32:
        raise ValueError('JSON nesting exceeds 32')
    if value is None or type(value) in (str, bool, int):
        return
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError('finite JSON required')
        return
    if type(value) not in (dict, list):
        raise TypeError('JSON values required')
    active = set() if active is None else active
    if id(value) in active:
        raise ValueError('cyclic JSON')
    active.add(id(value))
    try:
        if type(value) is dict:
            if any(type(key) is not str for key in value):
                raise TypeError('string JSON keys required')
            children = value.values()
        else:
            children = value
        for child in children:
            _json(child, depth + 1, active)
    finally:
        active.remove(id(value))


def resolve_setting(profiles, path):
    """Resolve first present path, distinguishing missing from blocked/null."""
    if type(profiles) is not list or len(profiles) > 64:
        raise TypeError('profiles must be a list of at most 64 exports')
    if (type(path) is not list or not 1 <= len(path) <= 32
            or any(type(key) is not str for key in path)):
        raise TypeError('path must contain 1..32 string keys')
    names = set()
    for profile in profiles:
        _json(profile)
        if (type(profile) is not dict or type(profile.get('version')) is not int
                or profile['version'] != 1 or type(profile.get('memory')) is not dict
                or type(profile.get('settings')) is not dict):
            raise ValueError('v1 export with memory/settings required')
        name = profile.get('name')
        if (type(name) is not str or not name.strip()
                or len(name.strip().encode('utf-8')) > 100):
            raise ValueError('invalid profile name')
        name = name.strip()
        if name in names:
            raise ValueError('duplicate profile identity')
        names.add(name)
    result = {'status': 'missing', 'source': None, 'path': list(path), 'trace': []}
    for profile in profiles:
        value = profile['settings']
        state = 'present'
        for key in path:
            if type(value) is not dict:
                state = 'blocked'
                break
            if key not in value:
                state = 'missing'
                break
            value = value[key]
        name = profile['name'].strip()
        result['trace'].append({'profile': name, 'state': state})
        if result['status'] == 'missing' and state != 'missing':
            result['source'] = name
            result['status'] = 'resolved' if state == 'present' else 'blocked'
            if state == 'present':
                result['value'] = copy.deepcopy(value)
    return result


def selftest():
    """Test precedence, absence, barriers, privacy and malformed exports."""
    def p(name, settings):
        return {'name': name, 'version': 1, 'memory': {'secret': 'NEVER'},
                'settings': settings, 'tags': ['PRIVATE']}
    chain = [p('user', {}), p('team', {'ui': {'language': 'اردو'}}),
             p('default', {'ui': {'language': 'en'}})]
    before = copy.deepcopy(chain)
    out = resolve_setting(chain, ['ui', 'language'])
    assert out['value'] == 'اردو' and out['source'] == 'team'
    assert [x['state'] for x in out['trace']] == ['missing', 'present', 'present']
    assert chain == before and 'NEVER' not in json.dumps(out)
    assert 'PRIVATE' not in json.dumps(out) and 'en' not in out.values()
    for value in (None, False, 0, '', [], {}):
        result = resolve_setting([p('A', {'x': value}), p('B', {'x': 9})], ['x'])
        assert result['status'] == 'resolved' and result['value'] == value
        assert type(result['value']) is type(value) and result['source'] == 'A'
    for ancestor in (None, False, 0, '', [], 'secret'):
        result = resolve_setting([p('A', {'ui': ancestor}), *chain], ['ui', 'language'])
        assert result['status'] == 'blocked' and result['source'] == 'A'
        assert 'value' not in result
    assert resolve_setting([], ['x'])['status'] == 'missing'
    assert 'value' not in resolve_setting(chain, ['missing'])
    assert resolve_setting([p('A', {'': {'a/b': 4}})], ['', 'a/b'])['value'] == 4
    nested = p('A', {'x': {'items': [1]}})
    result = resolve_setting([nested], ['x'])
    result['value']['items'].append(2)
    result['path'].append('other')
    assert nested['settings']['x']['items'] == [1]
    shared = {}; _json([shared, shared])  # repeated reference is not a cycle
    cycle = []; cycle.append(cycle)
    deep = 1
    for _ in range(34):
        deep = [deep]
    invalid = [None, {}, [p('A', {}), p(' A ', {})], [p('A', {})] * 65,
               [p('', {})], [p('x' * 101, {})], [p('A', [])],
               [dict(p('A', {}), version=True)], [dict(p('A', {}), version=2)],
               [dict(p('A', {}), memory=[])],
               [p('A', {'x': float('nan')})], [p('A', {'x': float('inf')})],
               [p('A', {1: 'invalid'})], [p('A', {'x': (1, 2)})],
               [p('A', {'x': cycle})], [p('A', {'x': deep})],
               [p('A', {'x': 1}), p('B', {'secret': float('nan')})]]
    for bad in invalid:
        try:
            resolve_setting(bad, ['x'])
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError('invalid exports accepted')
    for bad in (None, 'x', [], [1], ['x'] * 33):
        try:
            resolve_setting(chain, bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid path accepted')
    print('PROFILES fallback provenance selftests PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    try:
        request = json.load(sys.stdin)
        if type(request) is not dict or set(request) != {'profiles', 'path'}:
            raise ValueError('expected profiles and path fields only')
        result = resolve_setting(request['profiles'], request['path'])
    except (TypeError, ValueError, RecursionError):
        print('invalid fallback request', file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 0 if result['status'] == 'resolved' else 1


if __name__ == '__main__':
    sys.exit(main())
  
