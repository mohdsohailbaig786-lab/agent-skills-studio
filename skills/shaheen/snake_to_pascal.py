"""Convert underscore-delimited identifiers to Pascal case, retaining empty segments.

Usage: python3 snake_to_pascal.py 'input text' (or --test).
Input: one text argument. Output: one JSON value.
Missing argument: CLI usage error. Network: none.
"""
# Source: https://github.com/mahmoud/boltons
# Upstream: https://github.com/mahmoud/boltons/blob/f387b64c4b7c4267ea94bcfcd229923ab2f598ea/boltons/strutils.py (under2camel)
# License: BSD-3-Clause
# Copyright (c) 2013, Mahmoud Hashemi
#
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are
# met:
#
#
#     * Redistributions of source code must retain the above copyright
#       notice, this list of conditions and the following disclaimer.
#
#
#     * Redistributions in binary form must reproduce the above
#       copyright notice, this list of conditions and the following
#       disclaimer in the documentation and/or other materials provided
#       with the distribution.
#
#
#     * The names of the contributors may not be used to endorse or
#       promote products derived from this software without specific
#       prior written permission.
#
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

import argparse
import json


def snake_to_pascal(text):
    return "".join(part.capitalize() or "_" for part in text.split("_")) if text else ""


def selftest():
    assert snake_to_pascal("complex_tokenizer") == "ComplexTokenizer", 'normal'
    assert snake_to_pascal("__a__b") == "__A_B", 'messy'
    assert snake_to_pascal("") == "", 'incomplete'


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
        print(json.dumps(snake_to_pascal(args.text), ensure_ascii=False))
