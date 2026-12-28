"""Count supplied non-null fields across records.
Usage: echo '{"fields":["x"],"records":[{"x":0},{}]}' | python3 skills/kohinoor/field_coverage.py
Tests: python3 skills/kohinoor/field_coverage.py --test
Input: JSON object on stdin shaped as the example. Output: JSON on stdout.
Failure: invalid/incomplete input prints stderr and exits 2.
Network: none. Standard library only; no file writes or import-time actions.
Limits: Empty strings count as present; not schema or truth verification.
"""
import json
import sys


def strings(value):
    if not isinstance(value,list) or any(not isinstance(s,str) or not s.strip() for s in value):
        raise ValueError('nonempty string list required')
    return [s.strip() for s in value]


def run(d):
    if not isinstance(d,dict): raise ValueError('object required')
    fields = list(dict.fromkeys(strings(d.get('fields'))))
    rows = d.get('records')
    if not isinstance(rows,list) or any(not isinstance(r,dict) for r in rows): raise ValueError('object records required')
    return {f:sum(f in r and r[f] is not None for r in rows) for f in fields}


def selftest():
    # Normal, messy, incomplete; all deterministic and offline.
    assert run({'fields':['x'],'records':[{'x':0},{}]}) == {'x':1}
    assert run({'fields':[' x ','x'],'records':[{'x':None},{'x':''}]}) == {'x':1}
    try: run({})
    except ValueError: pass
    else: raise AssertionError('incomplete input accepted')
    print('field_coverage: normal, messy, incomplete PASS')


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
          
