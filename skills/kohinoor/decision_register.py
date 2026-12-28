"""Number explicit decision and rationale pairs.
Usage: echo '{"decisions":[{"decision":"A","rationale":"B"}]}' | python3 skills/kohinoor/decision_register.py
Tests: python3 skills/kohinoor/decision_register.py --test
Input: JSON object on stdin shaped as the example. Output: JSON on stdout.
Failure: invalid/incomplete input prints stderr and exits 2.
Network: none. Standard library only; no file writes or import-time actions.
Limits: No prose extraction, approval, evidence verification or persistence.
"""
import json
import sys


def strings(value):
    if not isinstance(value,list) or any(not isinstance(s,str) or not s.strip() for s in value):
        raise ValueError('nonempty string list required')
    return [s.strip() for s in value]


def run(d):
    if not isinstance(d,dict): raise ValueError('object required')
    rows = d.get('decisions')
    if not isinstance(rows,list): raise ValueError('decisions required')
    out = []
    for i,r in enumerate(rows,1):
        if not isinstance(r,dict): raise ValueError('object required')
        decision,rationale = strings([r.get('decision'),r.get('rationale')])
        out.append({'number':i,'decision':decision,'rationale':rationale})
    return out


def selftest():
    # Normal, messy, incomplete; all deterministic and offline.
    assert run({'decisions':[{'decision':'A','rationale':'B'}]}) == [{'number':1,'decision':'A','rationale':'B'}]
    assert run({'decisions':[{'decision':' A ','rationale':' B '}]})[0]['decision'] == 'A'
    try: run({'decisions':[{'decision':'A'}]})
    except ValueError: pass
    else: raise AssertionError('missing rationale accepted')
    try: run({})
    except ValueError: pass
    else: raise AssertionError('incomplete input accepted')
    print('decision_register: normal, messy, incomplete PASS')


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
          
