"""Count positional character mismatches plus unmatched trailing characters; not edit alignment.

Usage: python3 skills/shaheen/hamming_distance.py LEFT RIGHT (or --test).
Inputs: two strings. Output: one JSON value. No implicit trimming or case folding
except the transformations explicitly implemented below. Non-string API inputs
raise TypeError; missing CLI arguments cause a usage error.
Network: none. Standard library only; import has no side effects.
Limitations: Unicode code points, not grapheme clusters; short inputs recommended.
Phonetic keys are heuristic, not identity evidence or language identification.
"""
# Source: https://github.com/jamesturk/jellyfish
# Upstream: https://github.com/jamesturk/jellyfish/blob/c8fb4f86708522af264e445d3d5417750baa6607/python/jellyfish/_jellyfish.py
# License: MIT. Adaptation: standalone CLI, strict string guard, offline tests;
# upstream algorithm retained; jellyfish deprecation warning omitted.
# MIT License
# 
# Copyright (c) 2015 James Turk
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import argparse
import json

def _check_type(s):
    if not isinstance(s, str):
        raise TypeError('expected str')

def hamming_distance(s1, s2):
    _check_type(s1)
    _check_type(s2)

    # ensure length of s1 >= s2
    if len(s2) > len(s1):
        s1, s2 = s2, s1

    # distance is difference in length + differing chars
    distance = len(s1) - len(s2)
    for i, c in enumerate(s2):
        if c != s1[i]:
            distance += 1

    return distance

def selftest():
    assert hamming_distance('karolin', 'kathrin') == 3, 'normal'
    assert hamming_distance('A! ', 'a!') == 2, 'messy'
    assert hamming_distance('', 'abc') == 3, 'incomplete'
    try:
        hamming_distance('a', None)
    except TypeError:
        pass
    else:
        raise AssertionError('non-string input must fail')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('text', nargs='?')
    parser.add_argument('other', nargs='?')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS')
    elif args.text is None or args.other is None:
        parser.error('two text arguments are required unless --test is supplied')
    else:
        try:
            print(json.dumps(hamming_distance(args.text, args.other), ensure_ascii=False))
        except (TypeError, ValueError) as error:
            parser.error(str(error))
