"""Flag explicit labels outside a controlled vocabulary.
Usage: echo '{"allowed":["open"],"labels":["Other"]}' | python3 skills/kohinoor/vocabulary_audit.py
Tests: python3 skills/kohinoor/vocabulary_audit.py --test
Input: JSON object on stdin shaped as the example. Output: JSON on stdout.
Failure: invalid/incomplete input prints stderr and exits 2.
Network: none. Standard library only; no file writes or import-time actions.
Limits: Exact trimmed casefold matching; no fuzzy aliases or tag rollups.
"""
import json
import sys


def strings(value):
    if not isinstance(value,list) or any(not isinstance(s,str) or not s.strip() for s in value):
        raise ValueError('nonempty string list required')
    return [s.strip() for s in value]


def run(d):
    if not isinstance(d,dict): raise ValueError('object required')
    allowed = {x.casefold() for x in strings(d.get('allowed'))}
    labels = strings(d.get('labels'))
    return [{'index':i,'label':s} for i,s in enumerate(labels) if s.casefold() not in allowed]


def selftest():
    # Normal, messy, incomplete; all deterministic and offline.
    assert run({'allowed':['open'],'labels':['open']}) == []
    assert run({'allowed':[' OPEN '],'labels':['Open',' Other ']}) == [{'index':1,'label':'Other'}]
    try: run({})
    except ValueError: pass
    else: raise AssertionError('incomplete input accepted')
    print('vocabulary_audit: normal, messy, incomplete PASS')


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
          
