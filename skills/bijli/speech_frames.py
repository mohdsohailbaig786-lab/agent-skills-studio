"""Split mono audio into zero-padded overlapping rectangular speech frames.
Usage: python3 skills/bijli/speech_frames.py input.json
Example input: {"samples":[1,2,3],"frame_len":2,"frame_step":1}
Output: JSON numeric list/matrix on stdout; --test runs offline selftest().
Failures: missing/invalid/oversized input or I/O errors print to stderr and exit 2.
Network: none. Python standard library only; import has no I/O side effects.
Limits: vectors <=4096; matrices <=512 rows/8192 cells; finite numbers only.
Integer frame controls only; rectangular window, no FFT or speech recognition. Empty input yields one zero frame.
"""
# Source: https://github.com/jameslyons/python_speech_features
# Upstream commit: e280ac2b5797a3445c34820b0110885cd6609e5f
# Adapted from python_speech_features/sigproc.py:framesig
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
    x = vector(d['samples'])
    size = integer(d['frame_len'], 1, 4096)
    hop = integer(d['frame_step'], 1, size)
    count = 1 if len(x) <= size else 1 + math.ceil((len(x)-size)/hop)
    if count*size > 65536:
        raise ValueError('too many frame cells')
    padded = x + [0.0]*max(0, (count-1)*hop+size-len(x))
    return [padded[i*hop:i*hop+size] for i in range(count)]


def selftest():
    def normal():
        assert run({'samples':[1,2,3], 'frame_len':2, 'frame_step':1}) == [[1,2],[2,3]]
    def messy():
        assert run({'samples':[], 'frame_len':3, 'frame_step':2}) == [[0,0,0]]
        assert run({'samples':[1], 'frame_len':2, 'frame_step':1}) == [[1,0]]
    def adhura():
        for data in ({}, {'samples':[1], 'frame_len':0, 'frame_step':1}):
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
