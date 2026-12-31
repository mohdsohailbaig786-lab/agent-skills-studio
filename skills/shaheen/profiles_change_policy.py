"""PROFILES companion: default-deny settings change authorization preflight.

API audit(before, after, allowed, denied=None) takes same-identity decoded v1
exports and lists of nonempty string-key path arrays (literal keys, not dotted
syntax). An allowed path authorizes that whole subtree; denied overrides it.
Atomic additions/deletions/replacements touching ANY denied descendant are
blocked. An allowed child never authorizes replacing its parent. Existing
objects recurse, but added/deleted objects and arrays are atomic. Equality is
recursively type-sensitive: true != 1 != 1.0. Missing differs from JSON null.
Returns {ok, changes:[{path,operation,allowed}]}, never names/memory/values.
Paths themselves may be private. No rules + no changes passes; changes default
to denied. Memory and metadata are validated but NOT audited or copied: this
is only a settings gate, not authorization for importing a whole profile.
Finite acyclic JSON, nesting <=32, <=10000 visited values per export;
<=128 paths per policy. Reject duplicate paths and malformed profiles/policy.
No writes, active-user changes, storage, network or side effects. Revalidate
against live data before a separately authorized save (this is not a lock).
CLI stdin {before,after,allowed,denied?}; JSON stdout, 0 allowed, 1 blocked,
2 invalid request. Stdlib only. selftest()/--test uses synthetic data.
"""
import argparse
import copy
import json
import math
import sys


def _validate(value, depth=0, budget=None):
    if budget is None:
        budget = [10000]
    budget[0] -= 1
    if depth > 32 or budget[0] < 0:
        raise ValueError('JSON limits exceeded')
    kind = type(value)
    if kind is dict:
        if any(type(k) is not str for k in value):
            raise TypeError('string keys required')
        for child in value.values():
            _validate(child, depth + 1, budget)
    elif kind is list:
        for child in value:
            _validate(child, depth + 1, budget)
    elif kind is float:
        if not math.isfinite(value):
            raise ValueError('finite values required')
    elif kind not in (str, int, bool, type(None)):
        raise TypeError('JSON required')


def _profile(profile):
    _validate(profile)
    if (type(profile) is not dict or type(profile.get('version')) is not int
            or profile['version'] != 1 or type(profile.get('name')) is not str
            or not profile['name'].strip()
            or any(ord(c) < 32 for c in profile['name'])
            or type(profile.get('settings')) is not dict
            or type(profile.get('memory')) is not dict):
        raise ValueError('v1 profile export required')


def _paths(paths):
    if type(paths) is not list or len(paths) > 128:
        raise TypeError('policy list required')
    seen = set()
    for path in paths:
        if (type(path) is not list or not 1 <= len(path) <= 32
                or any(type(k) is not str for k in path)):
            raise ValueError('nonempty string-key paths required')
        key = tuple(path)
        if key in seen:
            raise ValueError('duplicate policy path')
        seen.add(key)
    return paths


def _equal(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if type(a) is list:
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    return a == b


def _prefix(a, b):
    return len(a) <= len(b) and a == b[:len(a)]


def audit(before, after, allowed, denied=None):
    """Review only settings changes, never apply them or reveal values."""
    _profile(before)
    _profile(after)
    if before['name'] != after['name']:
        raise ValueError('profile identity mismatch')
    allowed = _paths(allowed)
    denied = _paths([] if denied is None else denied)
    changes = []

    def record(path, operation):
        permitted = (any(_prefix(rule, path) for rule in allowed)
                     and not any(_prefix(rule, path) or _prefix(path, rule)
                                 for rule in denied))
        changes.append({'path': path, 'operation': operation,
                        'allowed': permitted})

    def walk(left, right, path):
        if _equal(left, right):
            return
        if type(left) is dict and type(right) is dict:
            for key in sorted(set(left) | set(right)):
                child = path + [key]
                if key not in left:
                    record(child, 'add')
                elif key not in right:
                    record(child, 'remove')
                else:
                    walk(left[key], right[key], child)
        else:
            record(path, 'replace')

    walk(before['settings'], after['settings'], [])
    return {'ok': all(c['allowed'] for c in changes), 'changes': changes}


def selftest():
    def p(settings):
        return {'version': 1, 'name': 'PRIVATE', 'settings': settings,
                'memory': {'SECRET': 'HIDDEN'}}
    before = p({'ui': {'size': 10, 'secret': 'HIDDEN'}, 'gone': None})
    after = p({'ui': {'size': 12, 'secret': 'HIDDEN'}, 'new': False})
    snapshot = copy.deepcopy((before, after))
    out = audit(before, after, [['ui'], ['new']])
    assert not out['ok']
    assert out['changes'] == [
        {'path': ['gone'], 'operation': 'remove', 'allowed': False},
        {'path': ['new'], 'operation': 'add', 'allowed': True},
        {'path': ['ui', 'size'], 'operation': 'replace', 'allowed': True}]
    assert (before, after) == snapshot
    assert audit(p({}), p({}), []) == {'ok': True, 'changes': []}
    assert not audit(p({}), p({'x': None}), [])['ok']
    assert audit(p({}), p({'x': None}), [['x']])['ok']
    assert not audit(p({}), p({'ui': {'size': 1}}), [['ui', 'size']])['ok']
    assert not audit(p({'ui': {}}), p({'ui': None}), [['ui']],
                     [['ui', 'secret']])['ok']
    assert not audit(p({}), p({'ui': {'size': 1}}), [['ui']],
                     [['ui', 'secret']])['ok']
    assert not audit(p({'ui': {'secret': 1}}), p({'ui': {'secret': 2}}),
                     [['ui']], [['ui', 'secret']])['ok']
    assert audit(p({'ui': {'size': 1}}), p({'ui': {'size': 2}}),
                 [['ui']], [['ui', 'secret']])['ok']
    for a, b in [(False, 0), (1, 1.0), ([1], [True]), ({'x': 1}, {'x': True})]:
        assert audit(p({'v': a}), p({'v': b}), [['v']])['changes']
    assert audit(p({'': {'a/b.c': 'اردو'}}), p({'': {'a/b.c': 'جی'}}),
                 [['', 'a/b.c']])['ok']
    assert not audit(p({}), p({'user': 1}), [['u']])['ok']
    assert all(s not in json.dumps(out) for s in ('PRIVATE', 'SECRET', 'HIDDEN'))
    out['changes'][0]['path'].append('detached')
    assert before == snapshot[0]
    cycle = {}; cycle['x'] = cycle
    invalid = [(p({}), p({}), [[]], None),
               (p({}), p({}), [['x'], ['x']], None),
               (p({}), p({}), [[1]], None),
               (p({}), p({}), [['x']] * 129, None),
               (p({}), p({}), [], {}), (p({}), p({}), [], [[]]),
               (p({}), dict(p({}), name='other'), [], None),
               (dict(p({}), version=True), p({}), [], None),
               (p({1: 2}), p({}), [], None),
               (p({'x': float('nan')}), p({}), [], None),
               (p({'x': object()}), p({}), [], None),
               (p(cycle), p({}), [], None),
               (p({'x': [0] * 10000}), p({}), [], None)]
    for args in invalid:
        try:
            audit(*args)
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError('invalid request accepted')
    print('PASS profiles_change_policy: default deny, subtree safety, privacy, limits')
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        return 0
    try:
        request = json.load(sys.stdin)
        if (type(request) is not dict or not {'before', 'after', 'allowed'} <= set(request)
                or set(request) - {'before', 'after', 'allowed', 'denied'}):
            raise ValueError('invalid request')
        result = audit(**request)
        print(json.dumps(result, allow_nan=False))
        return 0 if result['ok'] else 1
    except (TypeError, ValueError, UnicodeError, RecursionError):
        print('invalid settings change policy request', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
