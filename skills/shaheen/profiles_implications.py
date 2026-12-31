"""PROFILES companion: cross-setting implication audit, no storage or mutation.

API audit(profile, rules) -> {ok, checks}; profile is decoded v1 export.
Rule: {"when":{"path":["mode"],"equals":"voice"},
       "require":{"path":["voice","enabled"],"equals":true}}.
Every rule is an implication: if WHEN equals its literal, REQUIRE must match.
Missing/blocked WHEN is undetermined, not an inactive rule or a PASS. A known
nonmatch is inactive. Active missing/blocked/nonmatching REQUIRE is violated.
Null/false/zero/empty are present; equality is recursively type-sensitive
(including integer vs float, and bool vs integer). Lists compare in order.
Paths are 1..32 literal string dictionary keys, including empty/slash/dot keys;
no array indexing or path-string syntax. 0..128 rules, finite acyclic JSON,
max nesting 32 on exports and rules. Checks expose only rule indices, status
and path resolution states, NEVER setting values, names, paths or rule values.
No files, profile switching, memory/tags copying, repair or authorization.
This supplements per-path type contracts: it checks relationships, not schema.
Caller chooses business rules; a PASS does not establish security or intent.
CLI stdin {"profile":<export>,"rules":[...]}; JSON stdout. Exit 0 all satisfied/
inactive (including no rules), 1 violated/undetermined, 2 invalid input.
Offline stdlib; selftest()/--test use synthetic data only.
"""
import argparse
import copy
import json
import math
import sys


def _json(value, depth=0, active=None):
    if depth > 32:
        raise ValueError('JSON depth exceeds 32')
    kind = type(value)
    if value is None or kind in (str, bool, int):
        return
    if kind is float:
        if not math.isfinite(value):
            raise ValueError('finite JSON required')
        return
    if kind not in (dict, list):
        raise TypeError('JSON values required')
    active = set() if active is None else active
    if id(value) in active:
        raise ValueError('cyclic JSON')
    active.add(id(value))
    try:
        if kind is dict:
            if any(type(k) is not str for k in value):
                raise TypeError('string keys required')
            children = value.values()
        else:
            children = value
        for child in children:
            _json(child, depth + 1, active)
    finally:
        active.remove(id(value))


def _equal(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if type(a) is list:
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    return a == b


def _resolve(settings, path):
    value = settings
    for key in path:
        if type(value) is not dict:
            return 'blocked', None
        if key not in value:
            return 'missing', None
        value = value[key]
    return 'present', value


def audit(profile, rules):
    """Evaluate explicit implications; validate every input before evaluation."""
    _json(profile)
    if (type(profile) is not dict or type(profile.get('version')) is not int
            or profile['version'] != 1 or type(profile.get('memory')) is not dict
            or type(profile.get('settings')) is not dict):
        raise ValueError('v1 export required')
    name = profile.get('name')
    if (type(name) is not str or not name.strip()
            or len(name.strip().encode('utf-8')) > 100):
        raise ValueError('invalid profile name')
    if type(rules) is not list or len(rules) > 128:
        raise TypeError('rules must be a list of at most 128 entries')
    _json(rules)
    for rule in rules:
        if type(rule) is not dict or set(rule) != {'when', 'require'}:
            raise ValueError('when/require rule required')
        for clause in rule.values():
            if type(clause) is not dict or set(clause) != {'path', 'equals'}:
                raise ValueError('path/equals clause required')
            path = clause['path']
            if (type(path) is not list or not 1 <= len(path) <= 32
                    or any(type(k) is not str for k in path)):
                raise TypeError('path must contain 1..32 string keys')
    checks = []
    for index, rule in enumerate(rules):
        when, require = rule['when'], rule['require']
        ws, value = _resolve(profile['settings'], when['path'])
        rs = 'not-evaluated'
        if ws != 'present':
            status = 'undetermined'
        elif not _equal(value, when['equals']):
            status = 'inactive'
        else:
            rs, value = _resolve(profile['settings'], require['path'])
            status = ('satisfied' if rs == 'present'
                      and _equal(value, require['equals']) else 'violated')
        checks.append({'rule': index, 'status': status,
                       'when_state': ws, 'require_state': rs})
    return {'ok': all(c['status'] in ('satisfied', 'inactive') for c in checks),
            'checks': checks}


def selftest():
    """Exercise implication truth table, privacy, immutability and validation."""
    def p(settings):
        return {'version': 1, 'name': 'PRIVATE', 'memory': {'secret': 'HIDDEN'},
                'settings': settings, 'tags': ['SECRET']}
    def r(wp, wv, rp, rv):
        return {'when': {'path': wp, 'equals': wv},
                'require': {'path': rp, 'equals': rv}}
    def status(settings, rule):
        return audit(p(settings), [rule])['checks'][0]['status']
    rule = r(['mode'], 'voice', ['voice', 'enabled'], True)
    profile = p({'mode': 'voice', 'voice': {'enabled': True}})
    before = copy.deepcopy(profile)
    rules = [rule]
    before_rules = copy.deepcopy(rules)
    result = audit(profile, rules)
    assert result['ok'] and result['checks'][0]['status'] == 'satisfied'
    assert profile == before and rules == before_rules
    result['checks'][0]['status'] = 'changed'
    assert audit(profile, rules)['ok']
    assert status({'mode': 'text'}, rule) == 'inactive'
    assert status({}, rule) == 'undetermined'
    assert status({'mode': 'voice'}, rule) == 'violated'
    assert status({'mode': 'voice', 'voice': None}, rule) == 'violated'
    assert status({'mode': 'voice', 'voice': {'enabled': False}}, rule) == 'violated'
    assert status({'mode': {}}, rule) == 'inactive'
    assert status({'a': None}, r(['a', 'b'], 1, ['x'], 1)) == 'undetermined'
    for value in (None, False, 0, '', [], {}):
        assert status({'a': value, 'b': value}, r(['a'], value, ['b'], value)) == 'satisfied'
    assert status({'a': True, 'b': True}, r(['a'], 1, ['b'], True)) == 'inactive'
    assert status({'a': 1, 'b': 1.0}, r(['a'], 1, ['b'], 1)) == 'violated'
    assert status({'a': [True]}, r(['a'], [1], ['b'], 1)) == 'inactive'
    assert status({'a': {'x': True}}, r(['a'], {'x': 1}, ['b'], 1)) == 'inactive'
    assert status({'': {'a/b.c': None}, 'ب': 'جی'},
                  r(['', 'a/b.c'], None, ['ب'], 'جی')) == 'satisfied'
    assert audit(p({}), []) == {'ok': True, 'checks': []}
    result = audit(p({'PRIVATE-PATH': 'PRIVATE-VALUE'}),
                   [r(['PRIVATE-PATH'], 'PRIVATE-VALUE', ['HIDDEN'], 'SECRET')])
    assert result == {'ok': False, 'checks': [{'rule': 0, 'status': 'violated',
        'when_state': 'present', 'require_state': 'missing'}]}
    assert all(s not in json.dumps(result) for s in ('PRIVATE', 'HIDDEN', 'SECRET'))
    assert len(audit(profile, [rule] * 128)['checks']) == 128
    bad_profile = p({})
    bad_profile['version'] = True
    cycle = {}; cycle['cycle'] = cycle
    deep = {}; node = deep
    for _ in range(34):
        node['x'] = {}; node = node['x']
    invalid = [(None, []), (bad_profile, []), (p({}), {}),
               (p({}), [rule] * 129), (p({}), [{}]),
               (p({}), [r([], 1, ['b'], 2)]),
               (p({}), [r(['a'] * 33, 1, ['b'], 2)]),
               (p({}), [r([1], 1, ['b'], 2)]),
               (p({}), [r(['a'], float('nan'), ['b'], 1)]),
               (p({1: 2}), []), (p({'x': object()}), []),
               (p(cycle), []), (p(deep), [])]
    for bad, bad_rules in invalid:
        try:
            audit(bad, bad_rules)
        except (ValueError, TypeError):
            pass
        else:
            raise AssertionError('invalid request accepted')
    print('PASS profiles_implications: truth table, types, privacy, limits, no mutation')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        return 0
    try:
        request = json.load(sys.stdin)
        if type(request) is not dict or set(request) != {'profile', 'rules'}:
            raise ValueError('request fields')
        result = audit(request['profile'], request['rules'])
        print(json.dumps(result, allow_nan=False))
        return 0 if result['ok'] else 1
    except (ValueError, TypeError, UnicodeError, RecursionError):
        print('invalid or unsupported implication request', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
  
