"""KHABAR companion: compare saved editions by unique exact article link.
Usage: python3 skills/toofan/khabar_edition_delta.py < editions.json ; --test
Input: {before: {headlines: [...]}, after: {headlines: [...]}}.
Reports added/removed links, changed title/published fields and unchanged count.
Missing links are unknown positions; duplicate links are ambiguous and excluded
from BOTH sides. Does not infer retractions, truth, chronology or URL aliases.
No network/writes; stdlib only; trusted-size JSON, at most 10000 rows/edition.
"""
import argparse
import json
import sys
from urllib.parse import urlsplit


def index(edition):
    if not isinstance(edition, dict) or edition.get('ok', True) is not True:
        raise ValueError('successful edition object required')
    rows = edition.get('headlines')
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError('headlines list of at most 10000 required')
    found, unknown = {}, []
    for pos, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError('headline object required')
        link = row.get('link')
        if link is None or link == '':
            unknown.append(pos)
            continue
        if not isinstance(link, str) or any(c.isspace() for c in link):
            raise ValueError('absolute HTTP(S) link required')
        parts = urlsplit(link)
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username is not None or parts.password is not None:
            raise ValueError('absolute HTTP(S) link without credentials required')
        fields = {key: row.get(key) for key in ('title', 'published')}
        if any(v is not None and not isinstance(v, str) for v in fields.values()):
            raise ValueError('title/published must be strings or null')
        found.setdefault(link, []).append(fields)
    return found, unknown


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    before, bu = index(data.get('before'))
    after, au = index(data.get('after'))
    ambiguous = sorted(k for k in before.keys() | after.keys()
                       if len(before.get(k, [])) > 1 or len(after.get(k, [])) > 1)
    b = {k: v[0] for k, v in before.items() if k not in ambiguous}
    a = {k: v[0] for k, v in after.items() if k not in ambiguous}
    changes = []
    for link in sorted(b.keys() & a.keys()):
        fields = {k: {'before': b[link][k], 'after': a[link][k]}
                  for k in b[link] if b[link][k] != a[link][k]}
        if fields:
            changes.append({'link': link, 'fields': fields})
    return {'added': sorted(a.keys() - b.keys()), 'removed': sorted(b.keys() - a.keys()),
            'changed': changes, 'unchanged': len(b.keys() & a.keys()) - len(changes),
            'ambiguous_links': ambiguous, 'unknown_before': bu, 'unknown_after': au}


def selftest():
    def edition(*rows):
        return {'headlines': list(rows)}
    x = {'link': 'https://a.test/x', 'title': 'Old', 'published': 'today'}
    y = dict(x, title='New')
    z = {'link': 'https://a.test/z'}
    r = run({'before': edition(x, z), 'after': edition(y, {'link': 'https://a.test/n'})})
    assert r['added'] == ['https://a.test/n'] and r['removed'] == ['https://a.test/z']
    assert r['changed'][0]['fields'] == {'title': {'before': 'Old', 'after': 'New'}}
    r = run({'before': edition(x, x, {}), 'after': edition(y, {'link': ''})})
    assert r['ambiguous_links'] == [x['link']] and not r['changed'] and not r['added']
    assert r['unknown_before'] == [3] and r['unknown_after'] == [2]
    assert run({'before': edition(x), 'after': edition(x)})['unchanged'] == 1
    assert run({'before': edition(), 'after': edition()})['unchanged'] == 0
    for data in (None, {}, {'before': {'ok': False, 'headlines': []}, 'after': edition()},
                 {'before': edition({'link': '/relative'}), 'after': edition()},
                 {'before': edition({'link': 'https://u@a.test'}), 'after': edition()},
                 {'before': edition(dict(x, title=3)), 'after': edition()}):
        try:
            run(data)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid edition accepted')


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
