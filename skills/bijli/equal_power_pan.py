"""Pan mono samples into stereo with equal-power gains.
Usage: python3 skills/bijli/equal_power_pan.py input.json
Example input: {"samples":[1],"pan":0}
Inputs: JSON object with samples: finite mono array; pan: number in [-1,1].
Outputs: JSON on stdout; no file writes. --test runs offline selftest().
Failure: invalid/missing fields, nonfinite numbers or I/O errors exit 2 on stderr.
Network: none; Python standard library only. Imports have no side effects.
Limits: No binaural processing; no limiting; center channel amplitudes are sqrt(0.5).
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
    p = number(d['pan'])
    if not -1 <= p <= 1:
        raise ValueError('pan outside [-1,1]')
    angle = (p + 1) * math.pi / 4
    return [[v * math.cos(angle), v * math.sin(angle)] for v in samples(d['samples'])]


def selftest():
    # normal
    assert abs(run({'samples':[1], 'pan':0})[0][0] - math.sqrt(.5)) < 1e-12
    # messy / edge
    assert run({'samples':[], 'pan':-1}) == []
    # adhura / failure: missing data and invalid values
    for bad in [{}, {'samples':[1], 'pan':2}, {'samples':[float('nan')]}, None]:
        try:
            run(bad)
        except (ValueError, KeyError, TypeError, OverflowError):
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('equal_power_pan: normal messy adhura PASS')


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
      
