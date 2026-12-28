"""Measure sign transitions while ignoring exact-zero samples.
Usage: python3 skills/bijli/zero_crossing_rate.py input.json
Example input: {"samples":[-1,0,1,-1]}
Inputs: JSON object with samples: finite mono array.
Outputs: JSON on stdout; no file writes. --test runs offline selftest().
Failure: invalid/missing fields, nonfinite numbers or I/O errors exit 2 on stderr.
Network: none; Python standard library only. Imports have no side effects.
Limits: Rate denominator is adjacent NONZERO samples, not elapsed time; not pitch or speech detection.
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
    x = [v for v in samples(d['samples']) if v != 0]
    transitions = sum((a < 0) != (b < 0) for a, b in zip(x, x[1:]))
    return {'crossings': transitions, 'rate': transitions / (len(x)-1) if len(x)>1 else 0.0, 'nonzero_samples':len(x)}


def selftest():
    # normal
    assert run({'samples':[-1,1,-1]}) == {'crossings':2, 'rate':1.0, 'nonzero_samples':3}
    # messy / edge
    assert run({'samples':[-1,0,0,1]})['crossings'] == 1 and run({'samples':[]})['rate'] == 0
    # adhura / failure: missing data and invalid values
    for bad in [{}, {'samples':[None]}, {'samples':[float('nan')]}, None]:
        try:
            run(bad)
        except (ValueError, KeyError, TypeError, OverflowError):
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('zero_crossing_rate: normal messy adhura PASS')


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
      
