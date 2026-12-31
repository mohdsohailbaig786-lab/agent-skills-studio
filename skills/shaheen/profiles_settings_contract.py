"""PROFILES companion: read-only settings contract preflight for v1 exports.

Python: validate(profile, [{'path': ['ui', 'size'], 'type': 'integer'}])
CLI: python profiles_settings_contract.py < request.json
request.json: {"profile": <decoded export>, "rules": <list of rules>}
Test: python profiles_settings_contract.py --test
Rules select exact dictionary keys (path arrays, no dotted-path ambiguity).
required defaults true. Types: string, integer, number, boolean, object, array,
null. bool is NOT integer/number; number is finite. Extra settings are allowed.
Reports paths, statuses and type names only, never actual setting values.
No files, active users, storage, imports or settings are modified. Not a full
JSON Schema validator or a privacy guarantee: paths themselves can be private.
Offline stdlib. Deliberately separate from share views and profile diff/merge.
"""
import argparse
import json
import math
import sys

TYPES = {'string': str, 'integer': int, 'boolean': bool, 'object': dict,
         'array': list, 'null': type(None), 'number': (int, float)}


def _kind(value):
    """Use JSON type names without leaking values or treating bool as int."""
    for name in ('null', 'boolean', 'integer', 'string', 'object', 'array'):
        if type(value) is TYPES[name]:
            return name
    return 'number' if type(value) is float else 'unsupported'


def validate(profile, rules):
    """Return deterministic diagnostics; invalid contracts raise, not silently pass."""
    if not isinstance(profile, dict) or not isinstance(rules, list):
        raise TypeError('profile must be an object and rules an array')
    if (type(profile.get('version')) is not int or profile['version'] != 1
            or not isinstance(profile.get('name'), str) or not profile['name'].strip()
            or not isinstance(profile.get('memory'), dict)
            or not isinstance(profile.get('settings'), dict)):
        raise ValueError('expected a v1 profile export')
    seen = set()
    for rule in rules:
        if not isinstance(rule, dict) or set(rule) - {'path', 'type', 'required'}:
            raise ValueError('invalid rule fields')
        path = rule.get('path')
        if (not isinstance(path, list) or not path
                or any(not isinstance(key, str) or not key for key in path)):
            raise ValueError('path must be a nonempty string array')
        if not isinstance(rule.get('type'), str) or rule['type'] not in TYPES:
            raise ValueError('unknown type')
        if type(rule.get('required', True)) is not bool:
            raise ValueError('required must be boolean')
        if tuple(path) in seen:
            raise ValueError('duplicate rule path')
        seen.add(tuple(path))
    rows = []
    for rule in rules:
        node, status = profile['settings'], 'ok'
        for key in rule['path']:
            if not isinstance(node, dict):
                status = 'blocked'
                break
            if key not in node:
                status = 'missing' if rule.get('required', True) else 'optional-missing'
                break
            node = node[key]
        row = {'path': rule['path'][:], 'expected': rule['type'], 'status': status}
        if status in ('ok', 'blocked'):
            row['actual'] = _kind(node)
            if status == 'ok':
                valid = type(node) in ((int, float) if rule['type'] == 'number'
                                      else (TYPES[rule['type']],))
                if type(node) is float and not math.isfinite(node):
                    valid = False
                if not valid:
                    row['status'] = 'type-mismatch'
        rows.append(row)
    return {'ok': all(row['status'] in ('ok', 'optional-missing') for row in rows),
            'checks': rows}


def selftest():
    """Cover strict types, absent/null, nested blockers and detached diagnostics."""
    p = {'version': 1, 'name': 'demo', 'memory': {'secret': 'hidden'},
         'settings': {'ui': {'size': 12}, 'a.b': None, 'flag': True,
                      'language': 'اردو', 'token': 'hidden'}}
    rule = lambda path, kind, **kw: dict(path=path, type=kind, **kw)
    assert validate(p, [])['ok']
    good = [rule(['ui', 'size'], 'integer'), rule(['language'], 'string'),
            rule(['a.b'], 'null'), rule(['absent'], 'boolean', required=False)]
    result = validate(p, good)
    assert result['ok'] and result['checks'][-1]['status'] == 'optional-missing'
    result['checks'][0]['path'].clear()
    assert good[0]['path'] == ['ui', 'size'] and p['settings']['ui']['size'] == 12
    checks = validate(p, [rule(['flag'], 'integer'), rule(['missing'], 'null'),
                          rule(['ui', 'size', 'x'], 'string')])['checks']
    assert [r['status'] for r in checks] == ['type-mismatch', 'missing', 'blocked']
    assert 'hidden' not in json.dumps(validate(p, [rule(['token'], 'integer')]))
    for value, kind, ok in [(False, 'number', False), (1, 'number', True),
                            (1.5, 'number', True), (float('inf'), 'number', False),
                            (float('nan'), 'number', False), ([], 'array', True),
                            ({}, 'object', True), (None, 'null', True)]:
        q = dict(p, settings={'x': value})
        assert validate(q, [rule(['x'], kind)])['ok'] is ok
    bads = [[{}], [rule([], 'string')], [rule(['x'], 'unknown')],
            [rule(['x'], 'string', required=1)], [rule(['x'], 'string', extra=1)],
            [rule(['x'], 'string'), rule(['x'], 'integer')], [None]]
    for bad in bads:
        try:
            validate(p, bad)
        except (ValueError, TypeError):
            pass
        else:
            raise AssertionError('invalid contract accepted')
    for bad in ({}, dict(p, version=True), dict(p, settings=[]), None):
        try:
            validate(bad, [])
        except (ValueError, TypeError):
            pass
        else:
            raise AssertionError('invalid profile accepted')
    print('PROFILES settings contract selftests PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        request = json.load(sys.stdin)
        if not isinstance(request, dict) or set(request) != {'profile', 'rules'}:
            raise ValueError('request needs profile and rules')
        result = validate(request['profile'], request['rules'])
    except (ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if result['ok'] else 1)


if __name__ == '__main__':
    main()
