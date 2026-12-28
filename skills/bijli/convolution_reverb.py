"""Apply full finite convolution to mono audio with an explicit impulse response.
Usage: python3 skills/bijli/convolution_reverb.py input.json
Example JSON: {"samples":[1,2],"impulse":[1,0.5]}
Inputs: samples and nonempty impulse arrays, each at most 2048 finite samples. Unknown keys are ignored.
Outputs: JSON object on stdout; no output files. Offline, standard library only.
Failures: invalid/missing fields, nonfinite values or I/O errors print an error
on stderr and exit 2. Samples reject booleans/strings and absolute values >1e6;
arrays capped at 2048. Input JSON capped at 1 MB. No import-time I/O.
Limits: Direct O(N*M) convolution, not real-time; wet-only full tail; no normalization or dry mix.
Tests: python3 skills/bijli/convolution_reverb.py --test (normal, messy, adhura).
"""
import json
import math
import sys


def array(data, key):
    values = data.get(key)
    if not isinstance(values, list) or len(values) > 2048:
        raise ValueError(key + ' must be an array of at most 2048 numbers')
    if any(type(v) not in (int, float) or not math.isfinite(v) or abs(v) > 1000000 for v in values):
        raise ValueError(key + ' must contain finite numbers, absolute value <=1e6')
    return values


def number(data, key, low, high, strict=False):
    value = data.get(key)
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(key + ' must be finite numeric')
    if not low <= value <= high or (strict and value == low):
        raise ValueError(key + ' outside supported range')
    return value


def process(data):
    if not isinstance(data, dict):
        raise ValueError('input must be a JSON object')
    samples = array(data, 'samples')
    impulse = array(data, 'impulse')
    if not impulse:
        raise ValueError('impulse must not be empty')
    if not samples:
        return {'samples':[]}
    out = [0.0]*(len(samples)+len(impulse)-1)
    for i,a in enumerate(samples):
        for j,b in enumerate(impulse):
            out[i+j] += a*b
    return {'samples':out}


def test_normal():
    assert process({'samples':[1,2], 'impulse':[1,0.5]}) == {'samples':[1,2.5,1]}


def test_messy():
    assert process({'samples':[], 'impulse':[1], 'extra':0}) == {'samples':[]}


def test_adhura():
    for bad in ({}, [], {'samples':[True]}, {'samples':[float('nan')]}, {'samples':[1000001]}, {'samples':[0]*2049}, {'samples':[1], 'impulse':[]}):
        try:
            process(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')


def selftest():
    test_normal()
    test_messy()
    test_adhura()
    print('convolution_reverb: normal, messy, adhura PASS')


def main():
    if sys.argv[1:] == ['--test']:
        selftest()
        return 0
    try:
        if len(sys.argv) != 2:
            raise ValueError('supply one JSON file or --test')
        with open(sys.argv[1], encoding='utf-8') as source:
            raw = source.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('input exceeds 1 MB character limit')
        print(json.dumps(process(json.loads(raw)), allow_nan=False))
        return 0
    except (ValueError, OSError, OverflowError, RecursionError) as error:
        print('error: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
  
