"""Classify recorded HTTP status codes without sending requests.
Usage: python3 link_health.py < rows.json; python3 link_health.py --test
Input: JSON array of objects (URL strings for source_dedupe); see test examples.
Output: JSON on stdout. Invalid JSON or wrong input shape exits nonzero.
Network: none. Standard library only.
"""
import argparse
import json
import sys

def run(rows):
    out = []
    for r in rows:
        code = r.get('status_code')
        if isinstance(code,str) and len(code)==3 and code.isascii() and code.isdigit():
            code = int(code)
        label = 'unverified'
        if type(code) is int:
            if 200<=code<300: label = 'working'
            elif code in (301,302,303,307,308): label = 'redirect'
            elif code in (401,403,429): label = 'access limited'
            elif code in (404,410): label = 'missing'
            elif 500<=code<600: label = 'server error'
        out.append(dict(r, health=label))
    return out


def selftest():
    result = run([{'status_code':200},{'status_code':302}])
    if not ([r['health'] for r in result]==['working','redirect']):
        raise AssertionError('normal case failed')
    result = run([{'status_code':'403'},{'status_code':404},{'status_code':503}])
    if not ([r['health'] for r in result]==['access limited','missing','server error']):
        raise AssertionError('messy case failed')
    result = run([{'url':'https://a.test'}])
    if not (result[0]['health']=='unverified'):
        raise AssertionError('incomplete case failed')
    print('PASS: link_health (normal, messy, incomplete)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        return
    try:
        rows = json.load(sys.stdin)
        expected = dict
        if not isinstance(rows,list) or not all(isinstance(r,expected) for r in rows):
            raise ValueError('unexpected input shape')
        print(json.dumps(run(rows), allow_nan=False))
    except (TypeError, ValueError) as exc:
        parser.exit(2, f'Invalid input: {exc}\n')


if __name__ == '__main__':
    main()
