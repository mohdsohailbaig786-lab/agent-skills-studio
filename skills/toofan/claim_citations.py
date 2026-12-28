"""Audit supplied claims for source URLs and supporting quotes. Does not judge whether the quote proves the claim.
Usage: python3 claim_citations.py < rows.json; python3 claim_citations.py --test
Input: JSON array of objects (URL strings for source_dedupe); see test examples.
Output: JSON on stdout. Invalid JSON or wrong input shape exits nonzero.
Network: none. Standard library only.
"""
import argparse
import json
import sys

from urllib.parse import urlsplit

def run(rows):
    out = []
    for r in rows:
        url = (r.get('url') or '').strip()
        quote = (r.get('quote') or '').strip()
        try:
            p = urlsplit(url)
            valid = p.scheme in ('http','https') and bool(p.hostname)
        except ValueError:
            valid = False
        out.append(dict(r, status='cited' if valid and quote else 'needs_evidence'))
    return out


def selftest():
    result = run([{'claim':'Open','url':'https://a.test','quote':'Open'}])
    if not (result[0]['status']=='cited' and result[0]['quote']=='Open'):
        raise AssertionError('normal case failed')
    result = run([{'url':' https://a.test ','quote':'  Open '}])
    if not (result[0]['status']=='cited'):
        raise AssertionError('messy case failed')
    result = run([{'claim':'Open'}])
    if not (result[0]['status']=='needs_evidence'):
        raise AssertionError('incomplete case failed')
    print('PASS: claim_citations (normal, messy, incomplete)')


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
