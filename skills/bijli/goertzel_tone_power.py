"""Measure unnormalized squared DFT magnitude at one requested audio frequency.
Usage: python3 skills/bijli/goertzel_tone_power.py input.json
Example JSON: {"samples":[1,0,-1,0],"sample_rate":4,"frequency":1}
Inputs: samples, sample_rate >0 and frequency in [0,sample_rate/2]. Unknown keys are ignored.
Outputs: JSON object on stdout; no output files. Offline, standard library only.
Failures: invalid/missing fields, nonfinite values or I/O errors print an error
on stderr and exit 2. Samples reject booleans/strings and absolute values >1e6;
arrays capped at 2048. Input JSON capped at 1 MB. No import-time I/O.
Limits: No window, pitch detection or calibrated loudness; frequency need not be a DFT bin.
Tests: python3 skills/bijli/goertzel_tone_power.py --test (normal, messy, adhura).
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
    rate = number(data, 'sample_rate', 0, 1000000, strict=True)
    freq = number(data, 'frequency', 0, rate / 2)
    c = 2 * math.cos(2 * math.pi * freq / rate)
    a = b = 0.0
    for value in samples:
        q = value + c * a - b
        b, a = a, q
    return {'power': max(0.0, a*a + b*b - c*a*b)}


def test_normal():
    assert math.isclose(process({'samples':[1,0,-1,0], 'sample_rate':4, 'frequency':1})['power'], 4)


def test_messy():
    assert process({'samples':[], 'sample_rate':4, 'frequency':0, 'extra':True}) == {'power':0.0}


def test_adhura():
    for bad in ({}, [], {'samples':[True]}, {'samples':[float('nan')]}, {'samples':[1000001]}, {'samples':[0]*2049}, {'samples':[1], 'sample_rate':0, 'frequency':0}):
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
    print('goertzel_tone_power: normal, messy, adhura PASS')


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
  
