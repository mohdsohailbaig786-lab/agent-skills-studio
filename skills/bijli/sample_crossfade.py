"""Blend equal-length mono arrays with a linear fade.
Usage: python3 skills/bijli/sample_crossfade.py input.json
Example input: {"a":[1,1,1],"b":[0,0,0]}
Inputs: JSON object with a, b: equal-length finite mono arrays.
Outputs: JSON on stdout; no file writes. --test runs offline selftest().
Failure: invalid/missing fields, nonfinite numbers or I/O errors exit 2 on stderr.
Network: none; Python standard library only. Imports have no side effects.
Limits: Whole-array blend, not clip splicing; singleton uses midpoint; no equal-power curve.
"""
import json
import math
import sys


def number(v):
    if type(v) not in (int, float) or not math.isfinite(v):
        raise ValueError('expected finite number, not bool/string')
    return v


def samples(v):
    if not isinstance(v, list) or len(v) > 100000:
        raise ValueError('expected array with at most 100000 samples')
    return [number(x) for x in v]


def run(d):
    if not isinstance(d, dict):
        raise ValueError('expected JSON object')
    a, b = samples(d['a']), samples(d['b'])
    if len(a) != len(b):
        raise ValueError('length mismatch')
    if len(a) == 1:
        return [(a[0] + b[0]) / 2]
    return [x * (1 - i / (len(a)-1)) + b[i] * i / (len(a)-1) for i, x in enumerate(a)]


def selftest():
    # normal
    assert run({'a':[1,1,1], 'b':[0,0,0]}) == [1,.5,0]
    # messy / edge
    assert run({'a':[2], 'b':[-2]}) == [0] and run({'a':[], 'b':[]}) == []
    # adhura / failure: missing data and invalid values
    for bad in [{}, {'a':[1], 'b':[]}, {'samples':[float('nan')]}, None]:
        try:
            run(bad)
        except (ValueError, KeyError, TypeError, OverflowError):
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('sample_crossfade: normal messy adhura PASS')


if __name__ == '__main__':
    try:
        if sys.argv[1:] == ['--test']:
            selftest()
        elif len(sys.argv) == 2:
            with open(sys.argv[1], encoding='utf-8') as source:
                result = run(json.load(source))
            print(json.dumps(result, allow_nan=False))
        else:
            raise ValueError('use input.json or --test')
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        print('error: ' + str(exc), file=sys.stderr)
        sys.exit(2)
      
