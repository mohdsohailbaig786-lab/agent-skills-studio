"""Report absent integer ranges within explicit inclusive bounds.
Usage: echo '{"start":1,"end":5,"observed":[1,3,5]}' | python3 skills/kohinoor/sequence_gaps.py
Tests: python3 skills/kohinoor/sequence_gaps.py --test
Input: JSON object on stdin shaped as the example. Output: JSON on stdout.
Failure: invalid/incomplete input prints stderr and exits 2.
Network: none. Standard library only; no file writes or import-time actions.
Limits: Numeric inventory only; missing numbers do not prove missing events.
"""
import json
import sys


def strings(value):
    if not isinstance(value,list) or any(not isinstance(s,str) or not s.strip() for s in value):
        raise ValueError('nonempty string list required')
    return [s.strip() for s in value]


def run(d):
    if not isinstance(d,dict): raise ValueError('object required')
    a,b,seen = d.get('start'),d.get('end'),d.get('observed')
    if type(a) is not int or type(b) is not int or a>b: raise ValueError('ordered integer bounds required')
    if not isinstance(seen,list) or any(type(n) is not int or not a<=n<=b for n in seen): raise ValueError('observations must be within bounds')
    cursor,out = a,[]
    for n in sorted(set(seen)):
        if cursor<n: out.append([cursor,n-1])
        cursor=n+1
    if cursor<=b: out.append([cursor,b])
    return out


def selftest():
    # Normal, messy, incomplete; all deterministic and offline.
    assert run({'start':1,'end':5,'observed':[1,3,5]}) == [[2,2],[4,4]]
    assert run({'start':1,'end':4,'observed':[4,1,1]}) == [[2,3]]
    try: run({})
    except ValueError: pass
    else: raise AssertionError('incomplete input accepted')
    print('sequence_gaps: normal, messy, incomplete PASS')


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
          
