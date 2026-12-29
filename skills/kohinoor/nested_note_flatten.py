"""Flatten nested list containers in an explicit note bundle.
Usage: echo '{"items":["a",["b",["c"]]]}' | python3 skills/kohinoor/nested_note_flatten.py
Input: JSON object on stdin. Output: JSON on stdout; no persistence.
Failure: invalid/incomplete input prints error on stderr and exits 2.
Network: none; standard library only. No import-time actions.
Limits: Only lists are containers; dicts/strings/null are atomic. Max nesting 40, 10000 visited values. Not hierarchy lineage or deduplication.
Self-test: python3 skills/kohinoor/nested_note_flatten.py --test
"""
# Source repo: https://github.com/mahmoud/boltons
# Upstream commit: d31d821d56c8f7756af9c30a864077f2e5855321
# Adapted from boltons/iterutils.py flatten_iter(); local JSON validation and tests added.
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

def run(data):
    require(data, ('items',))
    if not isinstance(data['items'], list):
        raise ValueError('items must be a list')
    out, count = [], 0
    def visit(items, depth):
        nonlocal count
        if depth > 40:
            raise ValueError('nesting limit exceeded')
        for item in items:
            count += 1
            if count > 10000:
                raise ValueError('value budget exceeded')
            if isinstance(item, list):
                visit(item, depth + 1)
            else:
                out.append(item)
    visit(data['items'], 0)
    return {'items': out}

def selftest():
    assert run({'items': ['a', ['b', ['c']]]}) == {'items': ['a', 'b', 'c']}
    assert run({'items': [[], [None, {'text': ['kept']}], ' x ']})['items'] == [None, {'text': ['kept']}, ' x ']
    assert run({'items': []}) == {'items': []}
    try:
        run({'items': 'not a list'})
    except ValueError:
        pass
    else:
        raise AssertionError('scalar input accepted')
    for bad in ({}, None, []):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete input accepted')
    print('nested_note_flatten: normal, messy, incomplete PASS')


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
          
