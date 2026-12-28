"""Add one delayed dry-signal copy, retaining the full tail.
Usage: python3 skills/bijli/single_tap_echo.py input.json
Example input: {"samples":[1,0],"delay":2,"gain":0.5}
Inputs: JSON object with samples: finite mono array; delay: integer 1..100000; gain: finite number [-1,1].
Outputs: JSON on stdout; no file writes. --test runs offline selftest().
Failure: invalid/missing fields, nonfinite numbers or I/O errors exit 2 on stderr.
Network: none; Python standard library only. Imports have no side effects.
Limits: No feedback/reverb; can exceed unit amplitude; delay is samples, not milliseconds.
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
    x = samples(d['samples'])
    delay, gain = d['delay'], number(d['gain'])
    if type(delay) is not int or not 1 <= delay <= 100000 or abs(gain) > 1:
        raise ValueError('invalid delay or gain')
    if not x:
        return []
    out = x + [0.0] * delay
    for i, v in enumerate(x):
        out[i + delay] += gain * v
    return out


def selftest():
    # normal
    assert run({'samples':[1,0], 'delay':2, 'gain':.5}) == [1,0,.5,0]
    # messy / edge
    assert run({'samples':[], 'delay':1, 'gain':-1}) == []
    # adhura / failure: missing data and invalid values
    for bad in [{}, {'samples':[1], 'delay':0, 'gain':.5}, {'samples':[float('nan')]}, None]:
        try:
            run(bad)
        except (ValueError, KeyError, TypeError, OverflowError):
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('single_tap_echo: normal messy adhura PASS')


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
      
