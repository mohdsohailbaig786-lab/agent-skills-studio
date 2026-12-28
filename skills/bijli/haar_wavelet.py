"""Compute one orthonormal Haar analysis level of paired audio samples.
Usage: python3 skills/bijli/haar_wavelet.py input.json
Example JSON: {"samples":[1,1,2,2]}
Inputs: even-length samples (including empty); outputs approximation and detail arrays. Unknown keys are ignored.
Outputs: JSON object on stdout; no output files. Offline, standard library only.
Failures: invalid/missing fields, nonfinite values or I/O errors print an error
on stderr and exit 2. Samples reject booleans/strings and absolute values >1e6;
arrays capped at 2048. Input JSON capped at 1 MB. No import-time I/O.
Limits: One analysis level only; no inverse, padding, denoising or compression codec.
Tests: python3 skills/bijli/haar_wavelet.py --test (normal, messy, adhura).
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
    if len(samples) % 2:
        raise ValueError('samples length must be even')
    scale = math.sqrt(2)
    return {'approximation':[(a+b)/scale for a,b in zip(samples[::2],samples[1::2])], 'detail':[(a-b)/scale for a,b in zip(samples[::2],samples[1::2])]}


def test_normal():
    r = process({'samples':[1,1,2,2]})
    assert r['detail'] == [0,0] and math.isclose(r['approximation'][1], 2*math.sqrt(2))


def test_messy():
    assert process({'samples':[], 'extra':'ignored'}) == {'approximation':[], 'detail':[]}


def test_adhura():
    for bad in ({}, [], {'samples':[True]}, {'samples':[float('nan')]}, {'samples':[1000001]}, {'samples':[0]*2049}, {'samples':[1]}):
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
    print('haar_wavelet: normal, messy, adhura PASS')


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
  
