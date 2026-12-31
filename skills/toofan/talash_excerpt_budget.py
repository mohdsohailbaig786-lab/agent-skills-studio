"""TALASH companion: pack cited excerpts into a hard character budget.
Usage: python3 skills/toofan/talash_excerpt_budget.py < saved-summary-envelope.json
Input: {budget: int, summary: {ok: true, sentences: [{text, citation}]}}.
Accepts TALASH multi_source_summary sentences; renders each as text + newline +
[citation], separated by two newlines. Counts Unicode codepoints, including all
citation/format overhead (not tokens/bytes). Whole excerpts only, round-robin
by exact citation's first appearance; oversize candidates are skipped, not cut.
Outputs rendered text, original positions and omitted reasons. Greedy, not an
optimal knapsack, semantic summary, URL safety check or source verification.
Offline stdlib, no writes; --test; invalid input exits 2. Trusted-size input only.
"""
import argparse
import json
import sys
from urllib.parse import urlsplit


def run(data):
    if not isinstance(data, dict):
        raise ValueError('object required')
    budget, summary = data.get('budget'), data.get('summary')
    if type(budget) is not int or not 0 <= budget <= 1000000:
        raise ValueError('budget must be an integer in 0..1000000')
    if not isinstance(summary, dict) or summary.get('ok') is not True:
        raise ValueError('successful summary required; preserve failures upstream')
    rows = summary.get('sentences')
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError('at most 10000 sentences required')
    groups, seen, omitted = {}, set(), []
    for pos, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError('sentence object required')
        text, citation = row.get('text'), row.get('citation')
        if not isinstance(text, str) or not text.strip() or len(text) > 10000:
            raise ValueError('nonblank text of at most 10000 characters required')
        if not isinstance(citation, str) or len(citation) > 4000 or any(c.isspace() for c in citation):
            raise ValueError('HTTP(S) citation without whitespace required')
        parts = urlsplit(citation)
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username is not None or parts.password is not None:
            raise ValueError('HTTP(S) citation without credentials required')
        parts.port
        key = (text, citation)
        if key in seen:
            omitted.append({'position': pos, 'reason': 'duplicate'})
            continue
        seen.add(key)
        groups.setdefault(citation, []).append((pos, text, citation))
    chunks, selected, used = [], [], 0
    depth = 0
    while any(depth < len(group) for group in groups.values()):
        for group in groups.values():
            if depth >= len(group):
                continue
            pos, text, citation = group[depth]
            chunk = text + '\n[' + citation + ']'
            cost = len(chunk) + (2 if chunks else 0)
            if used + cost > budget:
                omitted.append({'position': pos, 'reason': 'budget'})
                continue
            chunks.append(chunk)
            selected.append({'position': pos, 'text': text, 'citation': citation})
            used += cost
        depth += 1
    return {'rendered': '\n\n'.join(chunks), 'characters': used,
            'remaining': budget - used, 'selected': selected,
            'omitted': sorted(omitted, key=lambda r: r['position']),
            'method': 'whole-excerpt greedy citation round-robin; codepoints not tokens'}


def selftest():
    a, b = 'https://a.test', 'https://b.test'
    def payload(rows, budget=1000):
        return {'budget': budget, 'summary': {'ok': True, 'sentences': rows}}
    def row(text, citation=a):
        return {'text': text, 'citation': citation}
    data = payload([row('A'), row('B'), row('C', b)])
    result = run(data)
    assert [r['position'] for r in result['selected']] == [1, 3, 2]
    assert result['characters'] == len(result['rendered'])
    assert data['summary']['sentences'][1]['text'] == 'B'
    cost = len('A\n[' + a + ']')
    assert run(payload([row('A')], cost))['remaining'] == 0
    assert not run(payload([row('A')], cost - 1))['selected']
    result = run(payload([row('X' * 50), row('é'), row('é')], cost))
    assert [r['position'] for r in result['selected']] == [2]
    assert result['omitted'] == [{'position': 1, 'reason': 'budget'}, {'position': 3, 'reason': 'duplicate'}]
    assert run(payload([], 0))['rendered'] == ''
    assert run(payload([row('A')], 0))['characters'] == 0
    for bad in ({}, payload([], True), payload([], -1), {'budget': 5, 'summary': {'ok': False, 'sentences': []}},
                payload([{}]), payload([row('x', '/relative')]), payload([row('x', 'https://u:p@a.test')]),
                payload([row('x', 'https://a.test:bad')]), payload([row(' ')])):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        print('PASS ' + __file__.rsplit('/', 1)[-1])
        return 0
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, TypeError, OverflowError) as exc:
        print('Invalid input: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
  
