"""Layer explicit prerequisites without executing tasks.
Usage: echo '{"graph":{"b":["a"],"a":[]}}' | python3 skills/kohinoor/dependency_layers.py
Tests: python3 skills/kohinoor/dependency_layers.py --test
Input: JSON object on stdin shaped as the example. Output: JSON on stdout.
Failure: invalid/incomplete input prints stderr and exits 2.
Network: none. Standard library only; no file writes or import-time actions.
Limits: Rejects unknown nodes and cycles; no inferred prerequisites.
"""
import json
import sys


def strings(value):
    if not isinstance(value,list) or any(not isinstance(s,str) or not s.strip() for s in value):
        raise ValueError('nonempty string list required')
    return [s.strip() for s in value]


def run(d):
    if not isinstance(d,dict): raise ValueError('object required')
    g = d.get('graph')
    if not isinstance(g,dict): raise ValueError('graph required')
    clean = {}
    for k,v in g.items():
        key = strings([k])[0]
        if key in clean: raise ValueError('normalized collision')
        clean[key] = set(strings(v))
    if any(x not in clean for deps in clean.values() for x in deps): raise ValueError('unknown dependency')
    done, layers = set(), []
    while len(done) < len(clean):
        ready = sorted(k for k,v in clean.items() if k not in done and v <= done)
        if not ready: raise ValueError('cycle')
        layers.append(ready)
        done.update(ready)
    return layers


def selftest():
    # Normal, messy, incomplete; all deterministic and offline.
    assert run({'graph':{'b':['a'],'a':[]}}) == [['a'],['b']]
    assert run({'graph':{' a ':[],'b':['a',' a ']}}) == [['a'],['b']]
    for g in ({'a':['a']},{'a':['missing']}):
        try: run({'graph':g})
        except ValueError: pass
        else: raise AssertionError('invalid graph accepted')
    try: run({})
    except ValueError: pass
    else: raise AssertionError('incomplete input accepted')
    print('dependency_layers: normal, messy, incomplete PASS')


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
          
