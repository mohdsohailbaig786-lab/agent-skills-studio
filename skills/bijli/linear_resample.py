"""Interpolate mono samples at an explicit positive rate ratio.
Usage: python3 skills/bijli/linear_resample.py input.json
Example input: {"samples":[0,1],"ratio":2}
Inputs: JSON object with samples: finite mono array; ratio: number in (0,16].
Outputs: JSON on stdout; no file writes. --test runs offline selftest().
Failure: invalid/missing fields, nonfinite numbers or I/O errors exit 2 on stderr.
Network: none; Python standard library only. Imports have no side effects.
Limits: No anti-alias filter: unsuitable for production downsampling; endpoint held; output ceil(N*ratio).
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
    x, ratio = samples(d['samples']), number(d['ratio'])
    if not 0 < ratio <= 16:
        raise ValueError('ratio outside (0,16]')
    count = math.ceil(len(x) * ratio)
    if count > 1000000:
        raise ValueError('output too large')
    out = []
    for i in range(count):
        pos = min(i / ratio, len(x)-1)
        left = int(pos)
        frac = pos - left
        out.append(x[left] * (1-frac) + x[min(left+1,len(x)-1)] * frac)
    return out


def selftest():
    # normal
    assert run({'samples':[0,1], 'ratio':2}) == [0,.5,1,1]
    # messy / edge
    assert run({'samples':[], 'ratio':.5}) == [] and run({'samples':[3], 'ratio':2}) == [3,3]
    # adhura / failure: missing data and invalid values
    for bad in [{}, {'samples':[1], 'ratio':0}, {'samples':[float('nan')]}, None]:
        try:
            run(bad)
        except (ValueError, KeyError, TypeError, OverflowError):
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('linear_resample: normal messy adhura PASS')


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
      
