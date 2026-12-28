"""Group HTTP URLs by canonical URL.
Usage: python3 source_dedupe.py < rows.json; python3 source_dedupe.py --test
Input: JSON array of objects (URL strings for source_dedupe); see test examples.
Output: JSON on stdout. Invalid JSON or wrong input shape exits nonzero.
Network: none. Standard library only.
"""
import argparse
import json
import sys

from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

def run(rows):
    groups = {}
    for raw in rows:
        try:
            p = urlsplit(raw.strip())
            if p.scheme not in ('http','https') or not p.hostname or p.username is not None:
                continue
            q = [(k,v) for k,v in parse_qsl(p.query, keep_blank_values=True) if not k.lower().startswith('utm_') and k.lower() not in ('gclid','fbclid')]
            key = urlunsplit((p.scheme,p.netloc.lower(),p.path or '/',urlencode(q),''))
            groups.setdefault(key, []).append(raw)
        except (ValueError, AttributeError):
            continue
    return groups


def selftest():
    result = run(['https://a.test'])
    if not (len(result)==1):
        raise AssertionError('normal case failed')
    result = run([' https://A.test/?utm_source=x&id=1#top','https://a.test/?id=1','https://a.test/?id=2'])
    if not (len(result)==2 and len(result['https://a.test/?id=1'])==2):
        raise AssertionError('messy case failed')
    result = run(['bad'])
    if not (result=={}):
        raise AssertionError('incomplete case failed')
    print('PASS: source_dedupe (normal, messy, incomplete)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        return
    try:
        rows = json.load(sys.stdin)
        expected = str
        if not isinstance(rows,list) or not all(isinstance(r,expected) for r in rows):
            raise ValueError('unexpected input shape')
        print(json.dumps(run(rows), allow_nan=False))
    except (TypeError, ValueError) as exc:
        parser.exit(2, f'Invalid input: {exc}\n')


if __name__ == '__main__':
    main()
