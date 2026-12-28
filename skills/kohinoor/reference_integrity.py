"""Audit explicit links against an ID inventory.
Usage: echo '{"ids":["a"],"links":[["a","b"]]}' | python3 skills/kohinoor/reference_integrity.py
Tests: python3 skills/kohinoor/reference_integrity.py --test
Input: JSON object on stdin shaped as the example. Output: JSON on stdout.
Failure: invalid/incomplete input prints stderr and exits 2.
Network: none. Standard library only; no file writes or import-time actions.
Limits: No transitive resolution; trimmed case-sensitive IDs.
"""
import json
import sys


def strings(value):
    if not isinstance(value,list) or any(not isinstance(s,str) or not s.strip() for s in value):
        raise ValueError('nonempty string list required')
    return [s.strip() for s in value]


def run(d):
    if not isinstance(d,dict): raise ValueError('object required')
    ids = strings(d.get('ids'))
    links = d.get('links')
    if not isinstance(links, list): raise ValueError('links required')
    out = []
    for pair in links:
        if not isinstance(pair, list) or len(pair) != 2: raise ValueError('link pair required')
        a, b = strings(pair)
        if a not in ids or b not in ids: out.append([a,b])
    return out


def selftest():
    # Normal, messy, incomplete; all deterministic and offline.
    assert run({'ids':['a'],'links':[['a','a']]}) == []
    assert run({'ids':[' a '],'links':[['a ',' b']]}) == [['a','b']]
    try: run({})
    except ValueError: pass
    else: raise AssertionError('incomplete input accepted')
    print('reference_integrity: normal, messy, incomplete PASS')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]: raise ValueError('use stdin JSON or --test')
            print(json.dumps(run(json.load(sys.stdin)),ensure_ascii=False,sort_keys=True))
        except (ValueError,TypeError,RecursionError) as exc:
            print('Invalid input: '+str(exc),file=sys.stderr)
            sys.exit(2)
          
