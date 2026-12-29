"""Build a four-character Soundex phonetic key; English-oriented and not transliteration.

Usage: python3 skills/shaheen/soundex.py TEXT (or --test).
Inputs: one string. Output: one JSON value. No implicit trimming or case folding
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
import unicodedata

def _normalize(s):
    return unicodedata.normalize('NFKD', s)


def _check_type(s):
    if not isinstance(s, str):
        raise TypeError('expected str')

def soundex(s):
    _check_type(s)

    if not s:
        return ""

    s = _normalize(s)
    s = s.upper()

    replacements = (
        ("BFPV", "1"),
        ("CGJKQSXZ", "2"),
        ("DT", "3"),
        ("L", "4"),
        ("MN", "5"),
        ("R", "6"),
    )
    result = [s[0]]
    count = 1

    # find would-be replacement for first character
    for lset, sub in replacements:
        if s[0] in lset:
            last = sub
            break
    else:
        last = None

    for letter in s[1:]:
        for lset, sub in replacements:
            if letter in lset:
                if sub != last:
                    result.append(sub)
                    count += 1
                last = sub
                break
        else:
            if letter != "H" and letter != "W":
                # leave last alone if middle letter is H or W
                last = None
        if count == 4:
            break

    result += "0" * (4 - count)
    return "".join(result)

def selftest():
    assert soundex('Robert') == 'R163', 'normal'
    assert soundex('rUPERT') == 'R163', 'messy'
    assert soundex('') == '', 'incomplete'
    try:
        soundex(None)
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
            print(json.dumps(soundex(args.text), ensure_ascii=False))
        except (TypeError, ValueError) as error:
            parser.error(str(error))
