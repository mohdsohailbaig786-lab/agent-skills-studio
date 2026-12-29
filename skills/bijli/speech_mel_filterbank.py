"""Build triangular Mel-spaced weights for an existing real-FFT power spectrum.
Usage: python3 skills/bijli/speech_mel_filterbank.py input.json
Example input: {"nfilt":2,"nfft":16,"samplerate":16000,"lowfreq":0,"highfreq":8000}
Output: JSON numeric list/matrix on stdout; --test runs offline selftest().
Failures: missing/invalid/oversized input or I/O errors print to stderr and exit 2.
Network: none. Python standard library only; import has no I/O side effects.
Limits: vectors <=4096; matrices <=512 rows/8192 cells; finite numbers only.
Weights only: no FFT/MFCC extraction. Coincident FFT bins may yield degenerate/zero filters; no hidden bin deduplication. Bins clamped to available real-FFT range.
"""
# Source: https://github.com/jameslyons/python_speech_features
# Upstream commit: e280ac2b5797a3445c34820b0110885cd6609e5f
# Adapted from python_speech_features/base.py:get_filterbanks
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
    count = integer(d.get('nfilt',20), 1, 64)
    nfft = integer(d['nfft'], 2, 4096)
    rate = number(d['samplerate'], 1, 384000)
    low = number(d.get('lowfreq',0), 0, rate/2)
    high = number(d.get('highfreq',rate/2), 0, rate/2)
    if low >= high or count*(nfft//2+1) > 65536:
        raise ValueError('invalid band or matrix too large')
    a,b = 2595*math.log10(1+low/700),2595*math.log10(1+high/700)
    bins = [min(nfft//2,math.floor((nfft+1)*700*(10**((a+(b-a)*i/(count+1))/2595)-1)/rate)) for i in range(count+2)]
    bank = [[0.0]*(nfft//2+1) for _ in range(count)]
    for j in range(count):
        left,mid,right = bins[j:j+3]
        for i in range(left,mid):
            bank[j][i] = (i-left)/(mid-left)
        for i in range(mid,right):
            bank[j][i] = (right-i)/(right-mid)
    return bank


def selftest():
    def normal():
        r = run({'nfilt':1, 'nfft':8, 'samplerate':8000})
        assert len(r)==1 and len(r[0])==5 and max(r[0])==1
    def messy():
        r = run({'nfilt':2, 'nfft':2, 'samplerate':8000})
        assert len(r)==2 and all(0<=v<=1 for row in r for v in row)
        assert all(math.isfinite(v) for row in r for v in row)
    def adhura():
        for data in ({}, {'nfft':8,'samplerate':8000,'lowfreq':4000,'highfreq':4000}):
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
