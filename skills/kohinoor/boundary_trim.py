"""Trim explicit placeholder labels only from note-stream boundaries.
Usage: echo '{"items":["","a","","b",""],"marker":""}' | python3 skills/kohinoor/boundary_trim.py
Input: JSON object on stdin. Output: JSON on stdout; no persistence.
Failure: invalid/incomplete input prints error on stderr and exits 2.
Network: none; standard library only. No import-time actions.
Limits: Exact string match; interior placeholders stay. No whitespace normalization or global dedupe. Max 10000 labels.
Self-test: python3 skills/kohinoor/boundary_trim.py --test
"""
# Source repo: https://github.com/mahmoud/boltons
# Upstream commit: d31d821d56c8f7756af9c30a864077f2e5855321
# Adapted from boltons/iterutils.py strip_iter(), lstrip_iter(), rstrip_iter(); local JSON validation and tests added.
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
    require(data, ('items', 'marker'))
    items, marker = data['items'], data['marker']
    if not isinstance(items, list) or len(items) > 10000 or not all(isinstance(v, str) for v in items) or not isinstance(marker, str):
        raise ValueError('items must be string labels and marker a string')
    left, right = 0, len(items)
    while left < right and items[left] == marker:
        left += 1
    while right > left and items[right - 1] == marker:
        right -= 1
    return {'items': items[left:right], 'removed_left': left, 'removed_right': len(items) - right}

def selftest():
    assert run({'items': ['', 'a', '', 'b', ''], 'marker': ''}) == {'items': ['a', '', 'b'], 'removed_left': 1, 'removed_right': 1}
    assert run({'items': ['', '', ' ', '', 'x', ''], 'marker': ''})['items'] == [' ', '', 'x']
    assert run({'items': ['', ''], 'marker': ''}) == {'items': [], 'removed_left': 2, 'removed_right': 0}
    assert run({'items': [], 'marker': ''})['items'] == []
    for bad in ({}, None, []):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete input accepted')
    print('boundary_trim: normal, messy, incomplete PASS')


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
          
