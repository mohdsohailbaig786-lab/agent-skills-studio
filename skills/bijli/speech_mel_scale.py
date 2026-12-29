"""Convert speech feature frequency coordinates between Hertz and HTK Mel units.
Usage: python3 skills/bijli/speech_mel_scale.py input.json
Example input: {"values":[0,700],"direction":"hz_to_mel"}
Output: JSON numeric list/matrix on stdout; --test runs offline selftest().
Failures: missing/invalid/oversized input or I/O errors print to stderr and exit 2.
Network: none. Python standard library only; import has no I/O side effects.
Limits: vectors <=4096; matrices <=512 rows/8192 cells; finite numbers only.
HTK-style scale only, not a resampler or audio pitch shifter. Hz 0..384000; Mel 0..10000.
"""
# Source: https://github.com/jameslyons/python_speech_features
# Upstream commit: e280ac2b5797a3445c34820b0110885cd6609e5f
# Adapted from python_speech_features/base.py:hz2mel,mel2hz
# License: MIT; Copyright (c) 2013 James Lyons. Adaptation: Bijli, 2026.
# Changes: standard-library loops, bounded JSON interface, validation and offline tests.
# The MIT License (MIT)
# 
# Copyright (c) 2013 James Lyons
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy of
# this software and associated documentation files (the "Software"), to deal in
# the Software without restriction, including without limitation the rights to
# use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of
# the Software, and to permit persons to whom the Software is furnished to do so,
# subject to the following conditions:
# 
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
# FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
# COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
# IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
# CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

import json
import math
import sys


def number(v, low=-1000000, high=1000000):
    if type(v) not in (int,float) or not math.isfinite(v) or not low <= v <= high:
        raise ValueError('finite numeric value outside bounds')
    return float(v)


def integer(v, low, high):
    if type(v) is not int or not low <= v <= high:
        raise ValueError('integer outside bounds')
    return v


def vector(v):
    if not isinstance(v,list) or len(v)>4096:
        raise ValueError('expected at most 4096 numeric values')
    return [number(x) for x in v]


def matrix(v):
    if not isinstance(v,list) or not v or len(v)>512:
        raise ValueError('expected 1..512 feature rows')
    rows = [vector(row) for row in v]
    width = len(rows[0])
    if not width or any(len(row)!=width for row in rows) or len(rows)*width>8192:
        raise ValueError('nonempty rectangular matrix <=8192 cells required')
    return rows


def run(d):
    values = vector(d['values'])
    direction = d['direction']
    if direction not in ('hz_to_mel','mel_to_hz'):
        raise ValueError('invalid direction')
    upper = 384000 if direction == 'hz_to_mel' else 10000
    if any(v < 0 or v > upper for v in values):
        raise ValueError('frequency outside supported range')
    if direction == 'hz_to_mel':
        return [2595*math.log10(1+v/700.0) for v in values]
    return [700*(10**(v/2595.0)-1) for v in values]


def selftest():
    def normal():
        m = run({'values':[0,700], 'direction':'hz_to_mel'})
        assert m[0] == 0 and math.isclose(m[1],2595*math.log10(2))
        assert math.isclose(run({'values':[m[1]],'direction':'mel_to_hz'})[0],700)
    def messy():
        assert run({'values':[], 'direction':'hz_to_mel'}) == []
        assert run({'values':[0], 'direction':'mel_to_hz'}) == [0]
    def adhura():
        for data in ({}, {'values':[-1], 'direction':'hz_to_mel'}):
            try:
                run(data)
            except (KeyError,ValueError,TypeError):
                pass
            else:
                raise AssertionError('expected invalid input rejection')
        try:
            vector([True])
        except ValueError:
            pass
        else:
            raise AssertionError('boolean is not a sample')
    for test in (normal,messy,adhura):
        test()
    return True


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
        print('PASS normal messy adhura')
    else:
        try:
            if len(sys.argv)!=2:
                raise ValueError('provide input.json or --test')
            with open(sys.argv[1],encoding='utf-8') as handle:
                text = handle.read(1000001)
            if len(text)>1000000:
                raise ValueError('JSON exceeds one million characters')
            data = json.loads(text)
            if not isinstance(data,dict):
                raise ValueError('JSON object required')
            print(json.dumps(run(data),allow_nan=False))
        except (ValueError,TypeError,KeyError,OSError,OverflowError) as exc:
            print('Invalid input: '+str(exc),file=sys.stderr)
            sys.exit(2)
