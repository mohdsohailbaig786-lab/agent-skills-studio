"""Compute regression delta speech features using replicated edge frames.
Usage: python3 skills/bijli/speech_delta_features.py input.json
Example input: {"features":[[0],[1],[2]],"N":1}
Output: JSON numeric list/matrix on stdout; --test runs offline selftest().
Failures: missing/invalid/oversized input or I/O errors print to stderr and exit 2.
Network: none. Python standard library only; import has no I/O side effects.
Limits: vectors <=4096; matrices <=512 rows/8192 cells; finite numbers only.
Regression across feature frames, not adjacent raw-sample differences. Edge replication; no timestamps or acceleration features.
"""
# Source: https://github.com/jameslyons/python_speech_features
# Upstream commit: e280ac2b5797a3445c34820b0110885cd6609e5f
# Adapted from python_speech_features/base.py:delta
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
    rows = matrix(d['features'])
    n = integer(d.get('N',2), 1, 32)
    denominator = 2*sum(i*i for i in range(1,n+1))
    out = []
    for t in range(len(rows)):
        out.append([sum(i*rows[min(max(t+i,0),len(rows)-1)][j] for i in range(-n,n+1))/denominator for j in range(len(rows[0]))])
    return out


def selftest():
    def normal():
        assert run({'features':[[0],[1],[2]], 'N':1}) == [[0.5],[1.0],[0.5]]
    def messy():
        assert run({'features':[[3,-2]], 'N':2}) == [[0,0]]
        assert run({'features':[[1],[1]], 'N':32}) == [[0],[0]]
    def adhura():
        for data in ({}, {'features':[[1]], 'N':0}):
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
