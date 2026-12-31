"""PROFILES companion: conflict-aware three-way SETTINGS merge preflight.

Usage: python3 skills/shaheen/profiles_three_way.py < request.json
request: {"base": <v1 export>, "local": <v1 export>, "incoming": <v1 export>}
API: preflight(base, local, incoming) -> {ok, settings, conflicts}.
All exports must have the same exact nonblank name, integer version 1,
memory/settings objects. Only settings are merged: memory, tags and other
fields are never copied. No storage/active user changes, writes or network.
Unlike core two-way merge/diff, a common ancestor detects competing changes.
Independent nested edits combine; identical edits coalesce; deletion differs
from JSON null. Lists/scalars are atomic. Delete-vs-edit conflicts at the
ancestor path. Concurrent object additions combine; replacing a scalar with
different objects conflicts atomically. Equality is JSON type-sensitive.
On ANY conflict settings is null (no partial result to save accidentally),
conflicts are sorted path arrays with no values. On success settings is a
DETACHED full object and may contain private values: do not publish it.
Paths/keys can also be private. This is not a transaction or live-file lock;
revalidate against the actual base before a separately authorized save.
Input must be finite acyclic JSON, string keys, max nesting depth 32.
Invalid input raises TypeError/ValueError; CLI emits generic stderr, exit 2.
CLI JSON stdout; 0 clean merge, 1 conflicts. Offline stdlib; --test/selftest().
"""
import argparse
import copy
import json
import math
import sys

MISSING = object()


def _validate(value, depth=0):
    if depth > 32:
        raise ValueError('JSON nesting exceeds 32')
    kind = type(value)
    if kind is dict:
        if any(type(key) is not str for key in value):
            raise TypeError('JSON object keys must be strings')
        for child in value.values():
            _validate(child, depth + 1)
    elif kind is list:
        for child in value:
            _validate(child, depth + 1)
    elif kind is float:
        if not math.isfinite(value):
            raise ValueError('finite JSON numbers required')
    elif kind not in (str, int, bool, type(None)):
        raise TypeError('JSON value required')


def _equal(left, right):
    if left is MISSING or right is MISSING:
        return left is right
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(_equal(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(_equal(a, b) for a, b in zip(left, right))
    return left == right


def preflight(base, local, incoming):
    """Plan a settings-only merge; reject malformed exports before comparing."""
    for profile in (base, local, incoming):
        _validate(profile)
        if (type(profile) is not dict or type(profile.get('version')) is not int
                or profile['version'] != 1 or type(profile.get('name')) is not str
                or not profile['name'].strip() or type(profile.get('memory')) is not dict
                or type(profile.get('settings')) is not dict):
            raise ValueError('expected v1 profile exports')
    if not (base['name'] == local['name'] == incoming['name']):
        raise ValueError('profile identities differ')
    conflicts = []

    def detached(value):
        return MISSING if value is MISSING else copy.deepcopy(value)

    def combine(ancestor, left, right, path):
        if _equal(left, right):
            return detached(left)
        if _equal(ancestor, left):
            return detached(right)
        if _equal(ancestor, right):
            return detached(left)
        if (type(left) is dict and type(right) is dict
                and (type(ancestor) is dict or ancestor is MISSING)):
            before = {} if ancestor is MISSING else ancestor
            result = {}
            for key in sorted(set(before) | set(left) | set(right)):
                value = combine(before.get(key, MISSING), left.get(key, MISSING),
                                right.get(key, MISSING), path + [key])
                if value is not MISSING:
                    result[key] = value
            return result
        conflicts.append(path)
        return MISSING

    merged = combine(base['settings'], local['settings'], incoming['settings'], [])
    return {'ok': not conflicts, 'settings': None if conflicts else merged,
            'conflicts': conflicts}


def selftest():
    """Synthetic normal, messy, incomplete, boundary and invalid-input cases."""
    def p(settings):
        return {'version': 1, 'name': 'demo', 'memory': {'private': 'HIDDEN'},
                'settings': settings}
    b = p({'ui': {'size': 10, 'lang': 'en'}, 'delete': 1})
    l = p({'ui': {'size': 12, 'lang': 'en'}})
    r = p({'ui': {'size': 10, 'lang': 'اردو'}, 'delete': 1})
    snapshot = copy.deepcopy((b, l, r))
    out = preflight(b, l, r)
    assert out == {'ok': True, 'settings': {'ui': {'lang': 'اردو', 'size': 12}},
                   'conflicts': []}
    assert (b, l, r) == snapshot
    out['settings']['ui']['size'] = 99
    assert l['settings']['ui']['size'] == 12
    assert preflight(p({}), p({}), p({}))['settings'] == {}
    assert preflight(p({}), p({'new': {'a': 1}}), p({'new': {'b': 2}}))['settings'] == {'new': {'a': 1, 'b': 2}}
    assert preflight(p({'x': 1}), p({}), p({'x': 1}))['settings'] == {}
    assert preflight(p({'x': 1}), p({}), p({'x': None}))['conflicts'] == [['x']]
    assert preflight(p({}), p({'x': None}), p({}))['settings'] == {'x': None}
    assert preflight(p({'x': 0}), p({'x': 1}), p({'x': 1}))['ok']
    assert preflight(p({'x': 0}), p({'x': 1}), p({'x': True}))['conflicts'] == [['x']]
    assert preflight(p({'x': 0}), p({'x': {'a': 1}}), p({'x': {'b': 1}}))['conflicts'] == [['x']]
    assert preflight(p({'x': {'a': 1}}), p({}), p({'x': {'a': 2}}))['conflicts'] == [['x']]
    assert preflight(p({'a.b': []}), p({'a.b': [1]}), p({'a.b': [2]}))['conflicts'] == [['a.b']]
    out = preflight(p({}), p({'z': 'secret1', 'a': 1}), p({'z': 'secret2', 'a': 2}))
    assert out == {'ok': False, 'settings': None, 'conflicts': [['a'], ['z']]}
    assert 'secret' not in json.dumps(out) and 'HIDDEN' not in json.dumps(out)
    out['conflicts'][0].append('detached')
    assert preflight(p({}), p({'a': 1}), p({'a': 2}))['conflicts'] == [['a']]
    cycle = {}; cycle['x'] = cycle
    deep = {}; node = deep
    for _ in range(34):
        node['x'] = {}; node = node['x']
    for bad in (None, {}, dict(p({}), version=True), dict(p({}), name='other'),
                dict(p({}), memory=[]), p({'x': float('nan')}),
                p({1: 'bad'}), p({'x': (1,)}), p(cycle), p(deep)):
        try:
            preflight(p({}), p({}), bad)
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError('invalid export accepted')
    print('PROFILES three-way settings selftests PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        request = json.load(sys.stdin)
        if type(request) is not dict or set(request) != {'base', 'local', 'incoming'}:
            raise ValueError('three exports required')
        result = preflight(request['base'], request['local'], request['incoming'])
    except (TypeError, ValueError, RecursionError):
        parser.error('invalid three-way profile request')
    print(json.dumps(result, ensure_ascii=True, allow_nan=False, sort_keys=True))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
  
