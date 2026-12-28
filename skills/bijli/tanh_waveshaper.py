"""Apply a bounded monotonic tanh soft saturation curve.
Usage: python3 skills/bijli/tanh_waveshaper.py input.json
Example input: {"samples":[-1,0,1],"drive":2}
Inputs: JSON object with samples: finite mono array; drive: number in (0,100].
Outputs: JSON on stdout; no file writes. --test runs offline selftest().
Failure: invalid/missing fields, nonfinite numbers or I/O errors exit 2 on stderr.
Network: none; Python standard library only. Imports have no side effects.
Limits: Unnormalized tanh changes gain; introduces harmonics; no oversampling or anti-aliasing.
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
    x, drive = samples(d['samples']), number(d['drive'])
    if not 0 < drive <= 100:
        raise ValueError('drive outside (0,100]')
    return [math.tanh(v * drive) for v in x]


def selftest():
    # normal
    assert run({'samples':[0,1], 'drive':1}) == [0, math.tanh(1)]
    # messy / edge
    assert run({'samples':[-100,100], 'drive':100}) == [-1,1] and run({'samples':[], 'drive':1}) == []
    # adhura / failure: missing data and invalid values
    for bad in [{}, {'samples':[1], 'drive':-1}, {'samples':[float('nan')]}, None]:
        try:
            run(bad)
        except (ValueError, KeyError, TypeError, OverflowError):
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('tanh_waveshaper: normal messy adhura PASS')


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
      
