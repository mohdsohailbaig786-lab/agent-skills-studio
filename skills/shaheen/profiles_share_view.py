"""PROFILES companion v1: build an opt-in, allowlisted settings share view.

Python: share_view(json.loads(profiles.export_json('demo')), ['language'])
CLI: python3 skills/shaheen/profiles_share_view.py --keys language < profile.json
Test: python3 skills/shaheen/profiles_share_view.py --test

No storage access or active-user changes. Default shares NO settings. Name,
memory, tags and arbitrary top-level fields are never returned. Select only
reviewed TOP-LEVEL settings keys: a selected nested value is included in full.
This is not anonymization, encryption, or a complete/importable profile backup.
Private values may still exist inside a deliberately selected setting. Review
before sharing; CLI writes the view to stdout only. Stdlib, offline.
"""
import argparse
import json
import sys


def _json_copy(value):
    """Copy finite JSON values without silently coercing non-string object keys."""
    encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
    def validate(node):
        if type(node) is dict:
            if any(type(key) is not str for key in node):
                raise TypeError('JSON object keys must be strings')
            for child in node.values():
                validate(child)
        elif type(node) is list:
            for child in node:
                validate(child)
        elif node is not None and type(node) not in (str, int, float, bool):
            raise TypeError('unsupported JSON value')
    validate(value)
    return json.loads(encoded)


def share_view(profile, keys=()):
    """Return {'version': 1, 'settings': {...}, 'missing': [...]}.

    Accept a v1 exported profile dictionary. Missing requested keys are reported
    by name, not filled or guessed. Exact case-sensitive keys, no wildcard/path
    syntax. Empty selection returns no values. Caller objects remain untouched.
    Only selected values are JSON-validated; excluded data is never serialized.
    """
    if not isinstance(profile, dict):
        raise TypeError('profile must be a dictionary')
    if (type(profile.get('version')) is not int or profile['version'] != 1
            or not isinstance(profile.get('name'), str) or not profile['name'].strip()
            or not isinstance(profile.get('memory'), dict)
            or not isinstance(profile.get('settings'), dict)):
        raise ValueError('expected a v1 exported profile')
    if not isinstance(keys, (list, tuple)):
        raise TypeError('keys must be a list or tuple, not a string')
    if any(not isinstance(key, str) or not key for key in keys):
        raise ValueError('keys must be nonempty strings')
    settings = profile['settings']
    selected = {key: settings[key] for key in sorted(set(keys)) if key in settings}
    return {'version': 1, 'settings': _json_copy(selected),
            'missing': sorted(set(keys) - settings.keys())}


def selftest():
    p = {'version': 1, 'name': 'demo', 'memory': {'secret': 'never'},
         'settings': {'language': 'اردو', 'ui': {'sizes': [12]}, 'token': 'private'},
         'tags': ['private'], 'extra': 'private'}
    assert share_view(p) == {'version': 1, 'settings': {}, 'missing': []}
    result = share_view(p, ['ui', 'language', 'absent', 'language'])
    assert result == {'version': 1,
                      'settings': {'language': 'اردو', 'ui': {'sizes': [12]}},
                      'missing': ['absent']}
    result['settings']['ui']['sizes'].append(99)
    assert p['settings']['ui']['sizes'] == [12]
    assert share_view(p, ['Language'])['missing'] == ['Language']
    assert 'private' not in json.dumps(share_view(p, ['language']))
    for keys in ('language', None, {}, [1], ['']):
        try:
            share_view(p, keys)
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError('accepted invalid keys')
    for bad in (None, [], {}, dict(p, version=True), dict(p, memory=[]),
                dict(p, name=' '), dict(p, settings=[])):
        try:
            share_view(bad)
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError('accepted invalid profile')
    for value in (float('nan'), float('inf'), {1: 'bad'}, (1, 2), object()):
        dirty = dict(p, settings={'bad': value})
        assert share_view(dirty)['settings'] == {}
        try:
            share_view(dirty, ['bad'])
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError('accepted non-JSON setting')
    print('PROFILES share view selftest PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--keys', nargs='*', default=[])
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        result = share_view(json.load(sys.stdin), args.keys)
    except (TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
