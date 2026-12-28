"""Inventory saved robots.txt groups and sitemap directives. Not an access-decision engine: no wildcard matching or permission verdicts.
Usage: python3 skills/toofan/robots_inventory.py < input.txt
Example input: User-agent: *
Input: UTF-8 text on stdin. Output: JSON on stdout.
Failure: malformed/empty input raises ValueError; CLI exits 2 with stderr.
Network: none; standard library only. No files are written.
Self-test: python3 skills/toofan/robots_inventory.py --test (normal, messy, incomplete).
"""
import json
import sys


def parse(text):
    groups, sitemaps = [], []
    current = None
    has_rules = False
    for number, line in enumerate(text.splitlines(), 1):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        if ':' not in line:
            raise ValueError('missing colon on line %d' % number)
        key, value = (part.strip() for part in line.split(':', 1))
        key = key.lower()
        if key == 'sitemap':
            if not value:
                raise ValueError('empty sitemap')
            sitemaps.append(value)
        elif key == 'user-agent':
            if not value:
                raise ValueError('empty user-agent')
            if current is None or has_rules:
                current = {'agents': [], 'directives': []}
                groups.append(current)
                has_rules = False
            current['agents'].append(value)
        else:
            if current is None:
                raise ValueError('directive without user-agent')
            current['directives'].append({'name': key, 'value': value})
            has_rules = True
    if not groups and not sitemaps:
        raise ValueError('no directives')
    return {'groups': groups, 'sitemaps': sitemaps}


def selftest():
    assert parse('User-agent: *\nDisallow: /private')['groups'][0]['directives'] == [{'name': 'disallow', 'value': '/private'}]
    result = parse(' # comment\nUSER-AGENT: A\nUser-agent: B\nAllow: / # inline\nUser-agent: C\nDisallow:')
    assert [g['agents'] for g in result['groups']] == [['A', 'B'], ['C']]
    for bad in ['', 'User-agent:', 'Allow: /']:
        try:
            parse(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete robots accepted')

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
        print("PASS: normal, messy, incomplete")
    else:
        try:
            if len(sys.argv) != 1:
                raise ValueError("use stdin or --test")
            print(json.dumps(parse(sys.stdin.read()), ensure_ascii=False))
        except (ValueError, TypeError) as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(2)
          
