"""Build an alphabetic Match Rating phonetic code; distinct from Soundex and not semantic matching.

Usage: python3 skills/shaheen/match_rating_codex.py TEXT (or --test).
Inputs: one string. Output: one JSON value. No implicit trimming or case folding
except the transformations explicitly implemented below. Non-string API inputs
raise TypeError; empty/non-alphabetic input raises ValueError; missing CLI arguments cause a usage error.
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

def match_rating_codex(s):
    _check_type(s)

    # we ignore spaces
    s = s.upper().replace(" ", "")
    # any remaining non-alphabetic characters are invalid
    if not s.isalpha():
        raise ValueError("string must be alphabetic")

    codex = []

    prev = None
    first = True
    for c in s:
        # starting character
        # or consonant not preceded by same consonant
        if first or (c not in "AEIOU" and c != prev):
            codex.append(c)

        prev = c
        first = False

    # just use first/last 3
    if len(codex) > 6:
        return "".join(codex[:3] + codex[-3:])
    else:
        return "".join(codex)

def selftest():
    assert match_rating_codex('Smith') == 'SMTH', 'normal'
    assert match_rating_codex(' S m i t h ') == 'SMTH', 'messy'
    assert match_rating_codex('A') == 'A', 'incomplete'
    try:
        match_rating_codex('')
    except ValueError:
        pass
    else:
        raise AssertionError('empty input must fail')
    try:
        match_rating_codex(None)
    except TypeError:
        pass
    else:
        raise AssertionError('non-string input must fail')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('text', nargs='?')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS')
    elif args.text is None:
        parser.error('text is required unless --test is supplied')
    else:
        try:
            print(json.dumps(match_rating_codex(args.text), ensure_ascii=False))
        except (TypeError, ValueError) as error:
            parser.error(str(error))
