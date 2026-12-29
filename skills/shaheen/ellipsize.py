"""Bound preview text length with an ellipsis; not summarization.
Usage: python3 skills/shaheen/ellipsize.py --test
Library: from skills.shaheen.ellipsize import ellipsize
Inputs: see the function signature/docstring below. Outputs: returned text/list.
Failures: invalid types raise TypeError/AttributeError; invalid limits raise ValueError.
No network, dependencies, file writes or import side effects. Tests are offline.
"""
# Source: https://github.com/mahmoud/boltons
# Upstream commit: d31d821d56c8f7756af9c30a864077f2e5855321
# Upstream file: boltons/strutils.py (ellipsize)
# SPDX-License-Identifier: BSD-3-Clause
# Adaptation: standalone extraction, usage and deterministic selftests.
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
# 
import re
import typing

def ellipsize(text, max_len=160, *, ellipsis='…'):
    """Truncate *text* to at most *max_len* characters, cutting at the
    last space before the limit and appending *ellipsis*. The returned
    string, ellipsis included, is never longer than *max_len*.

    Text short enough to fit is returned unchanged:

    >>> ellipsize('Hello, World!', 16)
    'Hello, World!'

    Longer text is cut at a space, never mid-word, and trailing
    punctuation at the cut is stripped:

    >>> ellipsize('Beautiful is better than ugly. Explicit is better.', 31)
    'Beautiful is better than ugly…'

    A ``.`` between two digits is a decimal point, not sentence
    punctuation, and numbers are kept whole:

    >>> ellipsize('rates around 6.5% this week', 20)
    'rates around 6.5%…'

    A single token longer than *max_len* is hard-cut at the limit:

    >>> ellipsize('antidisestablishmentarianism', 10)
    'antidises…'

    Args:
        text (str): The string to truncate.
        max_len (int): Maximum length of the result, including the
            ellipsis. Must be greater than ``len(ellipsis)``.
        ellipsis (str): The suffix appended to truncated text.
            Defaults to ``'…'`` (U+2026, HORIZONTAL ELLIPSIS).
    """
    if max_len <= len(ellipsis):
        raise ValueError('expected max_len greater than length of'
                         ' ellipsis %r, not %r' % (ellipsis, max_len))
    if len(text) <= max_len:
        return text
    limit = max_len - len(ellipsis)
    cut_at = text.rfind(' ', 0, limit + 1)
    if cut_at <= 0:
        # no space boundary available, hard-cut mid-token
        return text[:limit] + ellipsis
    end = cut_at
    while end > 0:
        ch = text[end - 1]
        if ch.isspace() or ch in ',;:!?':
            end -= 1
        elif ch == '.' and not (end > 1 and text[end - 2].isdigit()
                                and text[end].isdigit()):
            # sentence-ending period; a "." between two digits is a
            # decimal point and is preserved (e.g. "6.5%")
            end -= 1
        else:
            break
    if not end:
        return text[:limit] + ellipsis
    return text[:end] + ellipsis

def selftest():
    assert ellipsize('Hello', 10) == 'Hello'  # normal
    assert ellipsize('hello, world again', 13) == 'hello, world…'  # messy punctuation
    assert ellipsize('', 2) == ''  # incomplete
    assert ellipsize('abcdefghijk', 5) == 'abcd…'
    try:
        ellipsize('x', 1)
    except ValueError:
        pass
    else:
        raise AssertionError('invalid limit accepted')
    print('ellipsize: PASS (normal, messy, incomplete, failure)')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        parser.print_help()
        
