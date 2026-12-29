"""Apply simultaneous literal label substitutions to supplied note text.
Usage: echo '{"text":"red blue","replacements":[["red","blue"],["blue","green"]]}' | python3 skills/kohinoor/literal_note_replace.py
Input: JSON object on stdin. Output: JSON on stdout; no persistence.
Failure: invalid/incomplete input prints error on stderr and exits 2.
Network: none; standard library only. No import-time actions.
Limits: Longest source key wins at each position; no cascading, regex, files or semantic editing. Max text 200000 chars, 100 keys each up to 1000 chars; output max 1000000 chars.
Self-test: python3 skills/kohinoor/literal_note_replace.py --test
"""
# Source repo: https://github.com/mahmoud/boltons
# Upstream commit: d31d821d56c8f7756af9c30a864077f2e5855321
# Adapted from boltons/strutils.py MultiReplace; local JSON validation and tests added.
# License: BSD-3-Clause. Upstream credit and terms follow unchanged.
# Copyright (c) 2013, Mahmoud Hashemi
# 
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are
# met:
# 
#     * Redistributions of source code must retain the above copyright
#       notice, this list of conditions and the following disclaimer.
# 
#     * Redistributions in binary form must reproduce the above
#       copyright notice, this list of conditions and the following
#       disclaimer in the documentation and/or other materials provided
#       with the distribution.
# 
#     * The names of the contributors may not be used to endorse or
#       promote products derived from this software without specific
#       prior written permission.
# 
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
# OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
# SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
# LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
# DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
# THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

import json
import sys


def require(data, fields):
    if not isinstance(data, dict) or any(k not in data for k in fields):
        raise ValueError('required fields: ' + ', '.join(fields))

import re


def run(data):
    require(data, ('text', 'replacements'))
    text, pairs = data['text'], data['replacements']
    if not isinstance(text, str) or len(text) > 200000 or not isinstance(pairs, list) or len(pairs) > 100:
        raise ValueError('expected bounded text and replacement pairs')
    mapping = {}
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(v, str) for v in pair):
            raise ValueError('each replacement must be two strings')
        key, value = pair
        if not key or key in mapping or max(len(key), len(value)) > 1000:
            raise ValueError('source keys must be unique, nonempty; pair strings max 1000 chars')
        mapping[key] = value
    if not mapping:
        return {'text': text}
    pattern = re.compile('|'.join(re.escape(k) for k in sorted(mapping, key=lambda k: -len(k))))
    parts, end, size = [], 0, 0
    for match in pattern.finditer(text):
        chunk = text[end:match.start()] + mapping[match.group()]
        size += len(chunk)
        if size > 1000000:
            raise ValueError('output budget exceeded')
        parts.append(chunk)
        end = match.end()
    parts.append(text[end:])
    if size + len(parts[-1]) > 1000000:
        raise ValueError('output budget exceeded')
    return {'text': ''.join(parts)}

def selftest():
    assert run({'text': 'red blue', 'replacements': [['red', 'blue'], ['blue', 'green']]}) == {'text': 'blue green'}
    assert run({'text': 'a.b ab a', 'replacements': [['a', 'X'], ['ab', 'Y'], ['a.b', 'Z']]}) == {'text': 'Z Y X'}
    assert run({'text': '', 'replacements': []}) == {'text': ''}
    try:
        run({'text': 'a', 'replacements': [['', 'x']]})
    except ValueError:
        pass
    else:
        raise AssertionError('empty source key accepted')
    for bad in ({}, None, []):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete input accepted')
    print('literal_note_replace: normal, messy, incomplete PASS')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError('expected stdin JSON or --test')
            print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
        except (ValueError, TypeError, RecursionError) as exc:
            print('error: ' + str(exc), file=sys.stderr)
            sys.exit(2)
          
