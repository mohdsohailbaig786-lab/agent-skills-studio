"""Measure grayscale tonal diversity in bits (not a perceptual quality score).
Usage: python3 skills/sitara/raster_entropy.py --data '{"image":[[0,0],[255,255]]}'
Tests: python3 skills/sitara/raster_entropy.py --test
Input: JSON object. Output: JSON numeric result/array/object on stdout.
Failure: invalid/incomplete input exits 2; selftest assertions exit nonzero.
Network: none. Dependencies: Python standard library only.
Limits: Integer grayscale values 0..255, at most 10000 pixels; no file decoding.
"""
# Source repo: https://github.com/scikit-image/scikit-image
# Upstream commit: 52119f7c079d200725812d32f4c8cfe7be1d2d74
# Source: https://github.com/scikit-image/scikit-image/blob/52119f7c079d200725812d32f4c8cfe7be1d2d74/src/_skimage2/measure/entropy.py
# Adapted from: shannon_entropy; standard-library 2D subset, stricter validation.
# License: BSD-3-Clause
# Copyright: 2009-2022 the scikit-image team
# 
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
# 1. Redistributions of source code must retain the above copyright
#    notice, this list of conditions and the following disclaimer.
# 2. Redistributions in binary form must reproduce the above copyright
#    notice, this list of conditions and the following disclaimer in the
#    documentation and/or other materials provided with the distribution.
# 3. Neither the name of the University nor the names of its contributors
#    may be used to endorse or promote products derived from this software
#    without specific prior written permission.
# .
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# ``AS IS'' AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE HOLDERS OR
# CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
# EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
# PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
# PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
# LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
# NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
# 

import argparse
import json
import math
import sys


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError('Expected a number')
    value = float(value)
    if not math.isfinite(value) or abs(value) > 1000000:
        raise ValueError('Number must be finite and bounded by 1000000')
    return value


def matrix(data):
    image = data['image']
    if not isinstance(image, list) or not image or not isinstance(image[0], list) or not image[0]:
        raise ValueError('Expected nonempty rectangular image')
    width = len(image[0])
    if len(image) * width > 10000 or any(not isinstance(row, list) or len(row) != width for row in image):
        raise ValueError('Ragged or oversized image')
    return [[number(x) for x in row] for row in image]


def points(data):
    raw = data['points']
    if not isinstance(raw, list) or not 2 <= len(raw) <= 1000:
        raise ValueError('Expected 2 to 1000 points')
    if any(not isinstance(p, list) or len(p) != 2 for p in raw):
        raise ValueError('Expected coordinate pairs')
    return [[number(x) for x in p] for p in raw]

def run(data):
    image = matrix(data)
    counts = {}
    for row in image:
        for value in row:
            if not value.is_integer() or not 0 <= value <= 255:
                raise ValueError('Expected integer grayscale 0..255')
            counts[value] = counts.get(value, 0) + 1
    total = sum(counts.values())
    return -sum((n / total) * math.log2(n / total) for n in counts.values())


def selftest():
    # normal
    assert math.isclose(run({'image': [[0, 0], [255, 255]]}), 1.0)
    # messy: whitespace and numeric strings are accepted
    assert run({'image': [[' 7 ', 7], ['7', 7]]}) == 0.0
    # adhura: incomplete input must fail explicitly
    try:
        run({})
    except (KeyError, ValueError, TypeError):
        pass
    else:
        raise AssertionError('adhura did not fail')
    print('raster_entropy: normal, messy, adhura PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--data', help='JSON object; see usage docstring')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        try:
            data = json.loads(args.data or '{}')
            if not isinstance(data, dict):
                raise ValueError('Expected JSON object')
            print(json.dumps(run(data), allow_nan=False))
        except (ValueError, TypeError, KeyError, OverflowError) as error:
            parser.exit(2, 'Invalid input: ' + str(error) + '\n')
          
